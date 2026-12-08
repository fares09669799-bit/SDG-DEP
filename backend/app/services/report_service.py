import json
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.governance import RoleType, compute_manifest_hash, record_audit_event, utc_now_str
from app.models.entities import (
    AAMWeightORM,
    ApprovalRequestORM,
    ForecastHorizonSummaryORM,
    ModelRegistryORM,
    ResearchReportORM,
)


def create_report_draft(
    db: Session,
    *,
    title_ar: str,
    title_en: str,
    report_type: str,
    vintage_id: str,
    actor_role: RoleType,
    actor_name: str | None = None,
) -> ResearchReportORM:
    """Create a structured Research Report draft bound to a Reproducibility Manifest."""
    approved_models = (
        db.query(ModelRegistryORM).filter(ModelRegistryORM.status == "APPROVED").all()
    )
    weights = db.query(AAMWeightORM).all()
    horizons = db.query(ForecastHorizonSummaryORM).all()

    manifest_hash = compute_manifest_hash(
        {
            "title_en": title_en,
            "vintage_id": vintage_id,
            "approved_models": [f"{m.id}:{m.version}" for m in approved_models],
            "weights": {w.model_id: w.weight for w in weights},
            "horizons": {h.horizon: h.demo_median_rate for h in horizons},
        }
    )

    rep_id = f"RPT-DEMO-{uuid4().hex[:5].upper()}"
    author = (actor_name or "").strip() or (
        "Principal Researcher" if actor_role == "principal" else "Research Analyst"
    )
    report = ResearchReportORM(
        id=rep_id,
        title_ar=title_ar,
        title_en=title_en,
        type=report_type,
        status="DRAFT",
        author=author,
        approved_by=None,
        published_at=utc_now_str()[:10],
        vintage_id=vintage_id,
        manifest_hash=manifest_hash,
    )
    db.add(report)

    record_audit_event(
        db,
        actor=author,
        actor_role=actor_role,
        action_type="RESEARCH_REPORT_DRAFTED",
        target_artifact=rep_id,
        vintage_id=vintage_id,
        manifest_hash=manifest_hash,
        payload={"type": report_type, "title_en": title_en},
    )
    db.commit()
    db.refresh(report)
    return report


def submit_report_for_publication(
    db: Session,
    *,
    report_id: str,
    actor_role: RoleType,
    actor_name: str | None = None,
) -> ApprovalRequestORM:
    """Queue a DRAFT report in the Human Approval Center for Principal Researcher sign-off."""
    rep = db.query(ResearchReportORM).filter(ResearchReportORM.id == report_id).first()
    if rep is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if rep.status == "PUBLISHED":
        raise HTTPException(status_code=409, detail="Report is already published.")

    rep.status = "IN_REVIEW"
    author = (actor_name or "").strip() or (
        "Principal Researcher" if actor_role == "principal" else "Research Analyst"
    )
    req = ApprovalRequestORM(
        id=f"APR-RPT-{uuid4().hex[:5].upper()}",
        type="REPORT_PUBLICATION",
        title_ar=f"طلب نشر تقرير: {rep.title_ar}",
        title_en=f"Report Publication Request: {rep.title_en}",
        target_ref=f"{rep.id} / {rep.vintage_id}",
        target_entity_id=rep.id,
        submitted_by=author,
        submitted_at=utc_now_str(),
        status="PENDING",
        checklist_completed=True,
        summary_ar="مرتبط ببيان إعادة الإنتاج وشروط التمييز المعرفي (DEMO).",
        summary_en="Bound to Reproducibility Manifest and epistemic labeling checks (DEMO).",
    )
    db.add(req)

    record_audit_event(
        db,
        actor=author,
        actor_role=actor_role,
        action_type="REPORT_SUBMITTED_FOR_APPROVAL",
        target_artifact=f"{req.id} <- {rep.id}",
        vintage_id=rep.vintage_id,
        payload={"report_id": rep.id, "manifest_hash": rep.manifest_hash},
    )
    db.commit()
    db.refresh(req)
    return req


def build_report_manifest_bundle(
    db: Session,
    report_id: str,
    *,
    actor_role: RoleType = "principal",
) -> dict[str, object]:
    """Assemble full reproducible JSON manifest bundle for a research report."""
    rep = db.query(ResearchReportORM).filter(ResearchReportORM.id == report_id).first()
    if rep is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if actor_role == "viewer" and rep.status != "PUBLISHED":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers may only access PUBLISHED research reports.",
        )

    models = db.query(ModelRegistryORM).filter(ModelRegistryORM.status == "APPROVED").all()
    weights = db.query(AAMWeightORM).all()
    horizons = db.query(ForecastHorizonSummaryORM).all()

    return {
        "report": {
            "id": rep.id,
            "titleAr": rep.title_ar,
            "titleEn": rep.title_en,
            "status": rep.status,
            "author": rep.author,
            "approvedBy": rep.approved_by,
            "publishedAt": rep.published_at,
            "vintageId": rep.vintage_id,
            "manifestHash": rep.manifest_hash,
        },
        "reproducibilityManifest": {
            "isDemo": True,
            "approvedModelPool": [
                {"id": m.id, "name": m.name, "version": m.version, "horizons": json.loads(m.horizons_json)}
                for m in models
            ],
            "aamWeightsSnapshot": [
                {"modelId": w.model_id, "weight": w.weight, "bounds": [w.min_bound, w.max_bound]}
                for w in weights
            ],
            "horizonSummaries": [
                {
                    "horizon": h.horizon,
                    "isExploratory": h.is_exploratory,
                    "demoMedianRate": h.demo_median_rate,
                    "warningStatus": h.warning_status,
                    "thresholdMaturity": h.threshold_maturity,
                }
                for h in horizons
            ],
        },
    }


def render_report_document(
    db: Session,
    report_id: str,
    fmt: str,
    *,
    actor_role: RoleType = "principal",
) -> dict[str, str]:
    """Render a reproducible Research Report in Markdown or LaTeX + BibTeX format."""
    bundle = build_report_manifest_bundle(db, report_id, actor_role=actor_role)
    rep = bundle["report"]  # type: ignore[assignment]
    manifest = bundle["reproducibilityManifest"]  # type: ignore[assignment]
    models_lines = "\n".join(
        f"- `{m['id']}` ({m['name']} — `{m['version']}`)"
        for m in manifest["approvedModelPool"]  # type: ignore[index]
    )
    horizons_lines = "\n".join(
        f"| {h['horizon']} | {h['demoMedianRate']} | {h['warningStatus']} | {h['thresholdMaturity']} |"
        for h in manifest["horizonSummaries"]  # type: ignore[index]
    )

    if fmt == "latex":
        latex_models = "\n".join(
            f"  \\item \\texttt{{{m['id']}}} ({m['name']}, \\texttt{{{m['version']}}})"
            for m in manifest["approvedModelPool"]  # type: ignore[index]
        )
        content = (
            f"\\section*{{{rep['titleEn']}}}\n"  # type: ignore[index]
            f"\\textbf{{Report ID:}} \\texttt{{{rep['id']}}} \\\\\n"  # type: ignore[index]
            f"\\textbf{{Data Vintage:}} \\texttt{{{rep['vintageId']}}} \\\\\n"  # type: ignore[index]
            f"\\textbf{{Manifest Hash:}} \\texttt{{{rep['manifestHash']}}} \\\\\n"  # type: ignore[index]
            "\\textit{Disclaimer: All figures marked DEMO are demonstration placeholders only.}\n\n"
            "\\subsection*{Approved Model Pool (Governed AAM)}\n"
            "\\begin{itemize}\n"
            f"{latex_models}\n"
            "\\end{itemize}\n\n"
            "\\subsection*{BibTeX Citation}\n"
            "\\begin{verbatim}\n"
            f"@techreport{{sdgdep_{rep['id']},\n"  # type: ignore[index]
            f"  title = {{{rep['titleEn']}}},\n"  # type: ignore[index]
            f"  author = {{{rep['author']}}},\n"  # type: ignore[index]
            f"  year = {{2026}},\n"
            f"  note = {{Vintage: {rep['vintageId']}; Manifest: {rep['manifestHash']}}}\n"  # type: ignore[index]
            "}\n"
            "\\end{verbatim}\n"
        )
        return {"format": "latex", "filename": f"{rep['id']}.tex", "content": content}  # type: ignore[index]

    md_content = (
        f"# {rep['titleEn']}\n\n"  # type: ignore[index]
        f"- **Report ID:** `{rep['id']}` | **Status:** `{rep['status']}`\n"  # type: ignore[index]
        f"- **Author:** {rep['author']} | **Published:** {rep['publishedAt']}\n"  # type: ignore[index]
        f"- **Data Vintage:** `{rep['vintageId']}`\n"  # type: ignore[index]
        f"- **Reproducibility Manifest Hash:** `{rep['manifestHash']}`\n\n"  # type: ignore[index]
        "> **Methodological Notice:** Values marked `DEMO` are demonstration placeholders; 6–12m horizons are exploratory.\n\n"
        "## Approved Model Pool\n"
        f"{models_lines}\n\n"
        "## Multi-Horizon Summary (DEMO)\n"
        "| Horizon | Median Rate (DEMO) | Warning Status | Threshold Maturity |\n"
        "| :--- | :---: | :---: | :--- |\n"
        f"{horizons_lines}\n"
    )
    return {"format": "markdown", "filename": f"{rep['id']}.md", "content": md_content}  # type: ignore[index]
