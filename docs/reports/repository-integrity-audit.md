# SDG-DeP — Repository Integrity Audit Report (BATCH 0)

**تاريخ التدقيق:** 2026-12-08  
**النطاق:** تدقيق شامل للقراءة فقط (`Read-Only Repository Integrity Audit`) قبل بدء أي تعديل تصحيحي.  
**المرجع الرسمي:** `https://github.com/fares09669799-bit/SDG-DEP.git` (الفرع `main`).

---

## 1. فحص حالة Git والمقارنة مع GitHub (Git & Remote Parity Check)

| البند | النتيجة الفعلية المرصودة |
| :--- | :--- |
| **المسار الفعلي للمشروع** | `C:\Users\R\Downloads\المشروع` |
| **الفرع النشط (`git branch`)** | `main` |
| **نوع التجزئة (`object-format`)** | `sha256` |
| **آخر Commit محلي (`HEAD`)** | `d9071ec41ae22a60c05e9b3534b31a34523cba1165b8ec1c3d078a08b4f7f3e9` — `feat(phases-5-7): add economic analytics, shock sandbox, threshold registry, LaTeX export, CI, and Docker` |
| **Git Remote (`origin`)** | `https://github.com/fares09669799-bit/SDG-DEP.git` (`fetch` & `push`) |
| **آخر Commit على GitHub (`ls-remote`)** | `d9071ec41ae22a60c05e9b3534b31a34523cba1165b8ec1c3d078a08b4f7f3e9` (`HEAD` & `refs/heads/main`) |
| **الفارق بين المحلي والبعيد** | `0` commits ahead / `0` commits behind (`HEAD...origin/main`) |
| **حالة الملفات قبل كتابة هذا التقرير** | شجرة نظيفة تماماً (`clean working tree`, `0` تعديلات، `0` ملفات غير متتبعة غير متجاهلة) |
| **إجمالي الملفات المتتبعة (`git ls-files`)** | `111` ملفاً |

**سجل الالتزامات المحلية (6 التزامات متطابقة مع GitHub):**
1. `081d55ea` — `chore(foundation): initialize repository with governance docs and config`
2. `d480309a` — `feat(phase1): implement bilingual RTL/LTR research frontend foundation`
3. `b5377dfa` — `feat(phase2): implement governed FastAPI backend and API gateway`
4. `dd581236` — `feat(phase3): implement vintage diff, quantitative modeling, governed forecasts, and manifest reports`
5. `9efb5ce8` — `feat(phase4): add Alembic migrations, HS256 JWT auth, CSV ingestion, and Supabase alignment`
6. `d9071ec4` — `feat(phases-5-7): add economic analytics, shock sandbox, threshold registry, LaTeX export, CI, and Docker`

---

## 2. جرد الملفات والاعتماديات ونقاط النهاية (Repository Inventory)

### أ. توزيع الملفات التي تمت مراجعتها
- **الجذر والبنية التحتية (5 ملفات):** `.env.example`, `.gitignore`, `docker-compose.yml`, `.github/workflows/ci.yml`.
- **الوثائق الحالية (6 ملفات):** `docs/aam-governance.md`, `docs/information-architecture.md`, `docs/product-vision-and-methodology.md`, `docs/rbac-and-audit-governance.md`, `docs/supabase-schema-alignment.md`, `docs/visual-design-system.md`.
- **الخادم الخلفي `backend/` (45 ملفاً):**
  - Core: `config.py`, `database.py`, `governance.py`, `security.py`
  - Models & Schemas: `models/entities.py` (15 جدول ORM)، `schemas/domain.py`
  - Services: `aam_service.py`, `analytics_service.py`, `approval_service.py`, `forecast_service.py`, `ingestion_service.py`, `modeling_engine.py`, `report_service.py`, `seed.py`, `vintage_service.py`
  - API v1: `auth.py`, `dashboard.py`, `data_center.py`, `economics.py`, `regimes.py`, `models_aam.py`, `predictions.py`, `warnings.py`, `experiments.py`, `approvals.py`, `audit_reports.py`, `system.py`, `router.py`
  - Migrations: `alembic.ini`, `alembic/env.py`, `alembic/versions/de43951f9030_phase4_baseline.py`, `90d83a48f724_phase6_warning_thresholds.py`
  - Tests: `conftest.py`, `test_governance_and_api.py`, `test_phase3_engines.py`, `test_phase4_auth_and_ingestion.py`, `test_phase5_6_7.py`
- **الواجهة الأمامية `frontend/` (55 ملفاً):** `package.json`, `tsconfig*.json`, `vite.config.ts`, `tailwind.config.js`, `src/App.tsx`, `src/main.tsx`, `src/stores/usePlatformStore.ts`, `src/types/domain.ts`, `src/i18n/*`, `src/services/api/client.ts`, `src/services/mock/*`, `src/services/researchGateway.ts`, `src/components/*` (15 مكوّناً)، `src/pages/*` (13 صفحة).

### ب. الاعتماديات (Dependencies)
- **Backend (`backend/requirements.txt` & `pyproject.toml`):** `fastapi>=0.115.0`, `uvicorn>=0.32.0`, `sqlalchemy>=2.0.35`, `alembic>=1.14.0`, `pydantic>=2.9.0`, `pydantic-settings>=2.6.0`, `pytest>=8.3.0`, `httpx>=0.27.0` (+ optional `[postgres]: psycopg[binary]>=3.2.0`).
- **Frontend (`frontend/package.json`):** `react@^18.3.1`, `react-dom@^18.3.1`, `react-router-dom@^7.18.7`, `zustand@^5.0.2`, `@tanstack/react-query@^5.62.7`, `recharts@^2.15.0`, `lucide-react@^0.468.0`, `i18next@^27.2.11`, `react-i18next@^15.4.0`, `typescript@~5.6.3`, `vite@^6.0.6`, `tailwindcss@^3.4.17`.

### ج. نقاط النهاية الموجودة (`38` مساراً: `/health` + `37` تحت `/api/v1`)
- `System`: `GET /health`, `GET /api/v1/system/supabase-status`
- `Auth`: `POST /api/v1/auth/login`, `GET /api/v1/auth/me`, `POST /api/v1/auth/users`
- `Dashboard`: `GET /api/v1/dashboard/overview`
- `Data`: `GET /api/v1/data/bundle`, `GET /api/v1/data/quality`, `POST /api/v1/data/events`, `GET /api/v1/data/readiness`, `GET /api/v1/data/vintages/diff`, `POST /api/v1/data/vintages`, `POST /api/v1/data/ingest`
- `Economics & Regimes`: `GET /api/v1/economics/analytics`, `GET /api/v1/regimes/timeline`, `POST /api/v1/regimes/recompute`
- `Models & AAM`: `GET /api/v1/models`, `GET /api/v1/aam/overview`, `POST /api/v1/aam/recompute`
- `Predictions & Warnings`: `GET /api/v1/predictions/sandbox/templates`, `POST /api/v1/predictions/sandbox`, `GET /api/v1/predictions/{horizon}/backtest`, `POST /api/v1/predictions/run`, `GET /api/v1/predictions/{horizon}`, `GET /api/v1/warnings/thresholds`, `POST /api/v1/warnings/thresholds`
- `Experiments & Approvals`: `GET /api/v1/experiments`, `POST /api/v1/experiments`, `POST /api/v1/experiments/{exp_id}/submit`, `GET /api/v1/approvals`, `POST /api/v1/approvals/{request_id}/decide`
- `Audit & Reports`: `GET /api/v1/audit`, `GET /api/v1/audit/verify/{manifest_hash}`, `GET /api/v1/reports`, `POST /api/v1/reports`, `POST /api/v1/reports/{report_id}/submit`, `GET /api/v1/reports/{report_id}/manifest`, `GET /api/v1/reports/{report_id}/export`

---

## 3. تصنيف الملفات ذات البيانات التوضيحية والحسابات التقديرية والوظائف الناقصة

### أ. الملفات التي تحتوي على Mock / Seeded Demo Data
- `frontend/src/services/mock/dataFactory.ts` و`researchService.ts`: مجموعات بيانات عرض مصطنعة (`100.0–144.2 SDG`، نماذج وهمية، أوزان `AAM`، ونتائج `RMSE/Hit Rate` تجريبية).
- `frontend/src/services/researchGateway.ts` (الأسطر `110–134`, `342–350`, `382`, `428–434`): يحتوي قيماً ثابتة مدمجة (`latestSpreadPct: 31.7`, `mae: 1.8`, `rmse: 2.1`, `observedDeltaPct: 3.5`) خارج `services/mock/`.
- `backend/app/services/seed.py`: يبذر حسابات بحثية تجريبية بكلمة مرور افتراضية (`SDG-DeP-Dev!2026`) + بيانات `DEMO` + عتبات `EW-THRESH-7D-v1` و`EW-THRESH-30D-v1` بحالة `validated` غير مختبرة علمياً.

### ب. الملفات التي تحتوي على حسابات تقديرية / استدلالية ثابتة (Heuristic Calculations)
- `backend/app/services/forecast_service.py`: يستخدم `HORIZON_DRIFT_BASE` (`0.011`, `0.036`, `0.088`, `0.186`) و`HORIZON_SIGMA_BASE` (`1.6`, `3.8`, `7.4`, `16.5`) ومعادلة خطر انخفاض حاد استدلالية `(drift * 290.0) + (shockProb * 38.0)`.
- `backend/app/services/modeling_engine.py`: يستخدم معاملات ثابتة في `classify_regime_state` (أوزان `softmax` يدوية) و`run_rolling_backtest` (فرق خطوة واحدة مضروب في `drift_bias` و`horizon_scale`) و`compute_bounded_aam_weights` (مكافأة ثابتة `1.15` لأي معرف يحتوي `"HYB"`).
- `backend/app/services/analytics_service.py`: يستخدم `base_drift` ثابتاً في `run_sandbox_scenario` وصيغة خطية خطوة واحدة في `compute_backtest_replay`.

### ج. الوثائق الناقصة مقارنة بمتطلبات `BATCH 7`
- مفقود: `AGENTS.md`, `README.md` (في جذر المستودع), `docs/architecture.md`, `docs/implementation-roadmap.md`, `docs/data-governance.md`, و`docs/adr/*`.

---

## 4. سجل الأخطاء والمخاطر المكتشفة (Findings & Remediation Plan)

| المعرف | Batch | الملف / الموقع | الخطورة | الخطأ المكتشف وسببه الجذري | الأثر البحثي / الأمني | التعديل المقترح | الاختبارات المطلوبة |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| **F-01** | B1 | `backend/app/services/ingestion_service.py` (L62–70) | **CRITICAL (P0)** | `ingest_observation_batch` يبحث عن `date` ويُعدّل الصف في مكانه (`existing.official_rate = ...`, `existing.vintage_id = new_vintage_id`) بدلاً من إنشاء سجل مراجعة مستقل. | يدمر القيمة التاريخية الأصلية ويفشل استرجاع `Data Vintage` السابق وإعادة إنتاج التنبؤات. | تحويل `DataSeriesPointORM` إلى سجل Append-only وإضافة جدول/كيان `ObservationRevisionORM` يحفظ القيم السابقة وسبب المراجعة (`revision_reason`) مع عدم مسح الأصل أبداً. | اختبار إثبات بقاء الرصد الأصلي كما هو عند وصول قيمة معدلة، وتعدد المراجعات. |
| **F-02** | B1 | `backend/app/models/entities.py` (L7–18), `data_center.py` (L104–140) | **CRITICAL (P0)** | نقص الحقول الزمنية والمنهجية الحرجة: `source_code`, `observation_date`, `publication_date`, `retrieval_date`, `unit`, `market_segment`, `collection_method`, `revision_reason`، و`POST /data/events` يضيف صفوفاً مكررة لنفس التاريخ بدون ربط إصداري. | استحالة التحقق من توفر المعلومة لحظة التنبؤ (`available_at`) واحتمال تسرب بيانات مستقبلية (`Look-ahead Leakage`). | توسيع نموذج الرصد/المراجعة في Alembic Migration بحقول النسب والزمن الثلاثي (`observation_date`, `publication_date`, `retrieval_date`) ومعرّفات السوق والوحدة وطريقة الجمع. | اختبار منع تسرب البيانات ذات `publication_date > as_of` في استعلامات `As-Of`. |
| **F-03** | B1 | `backend/app/services/vintage_service.py` (L14–67) | **CRITICAL (P0)** | `compute_vintage_diff` يستعلم فقط `vintage_id == vintage_a` مقابل `vintage_b` دون حساب الحالة التراكمية `As-Of` للنقاط التي لم تُعدّل في الإصدار الأحدث. | مقارنة الإصدارات تعيد فروقاً ناقصة أو مضللة، ولا يوجد محرك استعلام `As-Of` يعيد بناء سلسلة كاملة لتاريخ معين. | بناء دالة `query_observations_as_of(db, as_of_timestamp / vintage_id)` تجمع أحدث مراجعة متاحة حتى ذلك التاريخ دون أي بيانات لاحقة. | اختبار استعادة حالتين مختلفتين عبر `As-Of` بدقة 100%. |
| **F-04** | B1 | `backend/app/services/vintage_service.py` (L70–84) | **HIGH (P0)** | `evaluate_readiness_gate` يعتمد على مطابقة نصية `"Official" in m.series_name_en` بدل حقل حرج هيكلي (`is_critical`) وبيانات الجودة الفعلية. | قد تنهار بوابة الجاهزية بصمت عند تغيير التسمية أو تعريبها. | إضافة حقل `is_critical` و`series_code` في `DataQualityMetricORM` والاعتماد عليه في البوابة. | اختبار حجب التنبؤ عند تعطل سلسلة موسومة `is_critical=True`. |
| **F-05** | B2 | `backend/app/services/forecast_service.py` (L25–37, L96–114), `modeling_engine.py`, `analytics_service.py` | **CRITICAL (P1)** | حسابات `HORIZON_DRIFT_BASE` و`HORIZON_SIGMA_BASE` و`risk_pct` ثابتة وتقديرية، وتُخزن في جداول التنبؤ وتُسجّل كـ `FORECAST_RUN_EXECUTED` دون فصل صريح بين التوضيحي (`DEMO / HEURISTIC`) والنماذج المدربة فعلياً. | يهدد النزاهة العلمية باعتبار ناتج معادلة ثابتة "تنبؤ ذكاء اصطناعي" أو "احتمالاً معايرًا". | إرفاق `Model Execution Metadata` الإلزامية (`modelId`, `modelVersion`, `trainingDataset`, `trainingVintage`, `featureSetVersion`, `modelStatus`, `uncertainty`, `dataSufficiency`, `epistemicStatus`: `DEMO/EXPERIMENTAL/RESEARCH/VALIDATED/PRODUCTION`) ومنع أي وسم `TRAINED`/`VALIDATED` بدون تدريب فعلي. | اختبار تحقق من رفض أو وسم أي ناتج تقديري بـ `DEMO` / `EXPERIMENTAL` ووجود كافة حقول Metadata. |
| **F-06** | B2 | `backend/app/services/seed.py` (L67–112, L305–355), `forecast_service.py` (L113) | **CRITICAL (P1)** | `seed.py` يضع `EW-THRESH-7D-v1` و`EW-THRESH-30D-v1` بحالة `validated` مع أرقام `demo_hit_rate` وهمية، و`forecast_service.py` يصنّف `7d/30d` تلقائياً كـ `validated`، و`ModelRegistryORM` يضع نماذج غير مدربة بحالة `APPROVED`. | تضليل الباحث والمشاهد بأن العتبات والنماذج معتمدة ومختبرة تاريخياً على السودان. | تحويل جميع العتبات الأولية (بما فيها مقترح 30 يوماً: `Yellow 5% / Orange 10% / Red 20%`) إلى `EXPERIMENTAL`، وإزالة وسم `validated` التلقائي، وتوضيح حالة النماذج كـ `DEMO_PLACEHOLDER` مع فصل النماذج المستهدفة (`EGARCH`, `XGBoost`, `Bi-LSTM`, `Transformer`, `Shock Memory`). | اختبار يثبت أن العتبات الجديدة والتجريبية تبدأ `EXPERIMENTAL` ولا تنتقل تلقائياً إلى `VALIDATED`. |
| **F-07** | B3 | `backend/app/services/modeling_engine.py` (L73–109), `analytics_service.py` (L105–138) | **HIGH (P1)** | محرك `run_rolling_backtest` و`compute_backtest_replay` يحسب فرق خطوة واحدة مضروباً بمعامل ثابت (`horizon_scale`) دون `Rolling-origin`، `Walk-forward`، `Point-in-time`، `Purging/Embargo`، مقارنة `Random Walk / ARIMA / GRU / Hybrid`، أو تقييم متعدد الأسواق والأنظمة. | نتائج اختبار تاريخي غير صالحة علمياً ولا تصلح للمفاضلة بين النماذج. | إعادة بناء إطار التقييم التاريخي ليدعم `Rolling-origin / Walk-forward`، بناء الأهداف حسب الأفق، `Embargo`، التقييم حسب النظام والسوق، ومقارنة خطوط الأساس مع تسجيل كامل البيانات الوصفية للتجربة. | اختبار عدم تسرب المستقبل في النوافذ المتدحرجة ووجود مقارنات الأساس. |
| **F-08** | B4 | `backend/app/core/config.py` (L8, L20–21), `governance.py` (L28–62) | **CRITICAL (P0)** | في الإنتاج: `auth_required` افتراضياً `False`، و`jwt_secret_key` يُولّد عشوائياً عند كل إقلاع (`secrets.token_hex(32)`)، و`get_role_context` يرجع `"principal"` افتراضياً عند غياب ترويسة `X-SDG-Role`، ولا يرفض `X-SDG-Role` في الإنتاج. | ثغرة أمنية خطيرة: إمكانية انتحال دور الباحث الرئيسي دون مصادقة أو انهيار التوقيع عبر إعادة التشغيل. | تفعيل `auth_required=True` تلقائياً عند `APP_ENV=production`، إجبار فشل الإقلاع (`RuntimeError`) إذا كان `jwt_secret_key` مفقوداً/ضعيفاً/افتراضياً في الإنتاج، تعطيل `X-SDG-Role` كلياً في الإنتاج، وخفض الافتراضي في التطوير إلى `viewer`. | اختبارات إقلاع فاشل لإعدادات إنتاجية غير آمنة ورفض `X-SDG-Role` في الإنتاج. |
| **F-09** | B4 | `backend/app/main.py` (L13–17), `seed.py` (L32–65) | **CRITICAL (P0)** | `main.py` يشغّل `seed_demo_data(db)` تلقائياً في `lifespan` لأي بيئة، بما فيها إنشاء حسابات بكلمة مرور افتراضية ثابتة. | خطر تلوث قاعدة بيانات بحثية حقيقية بحسابات وبيانات تجريبية. | حصر الـ Seed التلقائي بوضع `APP_ENV in ("development", "test")` مع علم صريح `ALLOW_DEMO_SEED`，ومنع إنشائه تماماً في `production`. | اختبار يثبت عدم إنشاء حسابات أو بيانات `DEMO` عند `APP_ENV=production`. |
| **F-10** | B4 | `audit_reports.py`, `approvals.py`, `models_aam.py`, `data_center.py`, `economics.py`, `warnings.py` | **HIGH (P0)** | عدة نقاط `GET` حساسة (`/audit`, `/approvals`, `/aam/overview`, `/data/vintages/diff`, `/reports/{id}/manifest`, `/reports/{id}/export`, `/warnings/thresholds`) لا تفرض `Depends(get_role_context)`؛ وبالتالي تتجاوز فحص JWT عند `AUTH_REQUIRED=true`. | تسرب سجلات التدقيق وطلبات الاعتماد والمسودات عند تفعيل المصادقة. | إضافة `Depends(get_role_context)` (أو `require_roles(...)` للعمليات المقيدة مثل مسودات/تصدير غير المنشور) على جميع النقاط المحمية. | اختبار `401 Unauthorized` على جميع النقاط الحساسة عند `AUTH_REQUIRED=true` بدون JWT. |
| **F-11** | B5 | `backend/app/main.py` (L14), `entities.py`, `alembic/` | **HIGH (P2)** | تشغيل `Base.metadata.create_all(bind=engine)` عند كل إقلاع حتى في الإنتاج، ونقص قيود Foreign Keys و`UniqueConstraint` (على `(date, vintage_id, source_code)` مثلاً). | تضارب محتمل مع Alembic في الإنتاج وإمكانية تكرار السجلات أو كسر المرجعية. | قصر `create_all` على الاختبارات/التطوير المحلي غير المهاجَر، واستخدام Alembic للمخطط الإنتاجي، وإضافة القيود والفهارس عبر Migration قابل للتراجع. | اختبار `alembic upgrade head` و`downgrade` وتوافق ORM مع المخطط وقيود التكرار. |
| **F-12** | B6 | `frontend/src/pages/*.tsx`, `researchGateway.ts`, `Header.tsx` | **HIGH (P2)** | غياب `isError / error` في `useQuery` في 12/13 صفحة، قلة `EmptyState`، وجود أرقام عرض ثابتة داخل `researchGateway.ts`، غياب محور مستقل للذهب (`XAU/USD` / `Gold-SDG`) عن الجنيه، وعدم وضوح حالات `EXPERIMENTAL` مقابل `DEMO` في بعض الجداول. | عند تعطل API تظهر الشاشات فارغة أو بأرقام قديمة مضللة دون تنبيه الباحث. | توحيد عقود API، إضافة `Loading/Error/Empty` موحدة لكل صفحة، نقل كافة بيانات العرض إلى `services/mock/`، إضافة عرض فصل الذهب والأسواق والوحدات، ووسم كل عتبة/تنبؤ بوضوح. | اختبارات Vitest للواجهات تغطي `Loading / Error / Empty`، RTL/LTR، ووسوم `DEMO/EXPERIMENTAL`. |
| **F-13** | B7 | `docs/` وroot directory | **MEDIUM (P3)** | غياب `AGENTS.md`, `README.md`, `docs/architecture.md`, `docs/implementation-roadmap.md`, `docs/data-governance.md`, و`docs/adr/`. | نقص المرجعية الموحدة بين المنهجية والشيفرة الفعلية. | إنشاء الوثائق الناقصة دون حذف أي وثيقة قائمة، ومواءمتها بدقة مع الوضع الفعلي (`DEMO / EXPERIMENTAL`). | مراجعة اتساق الوثائق مقابل المسارات والنقاط الفعلية. |
| **F-14** | B8 | `.github/workflows/ci.yml`, `frontend/package.json` | **MEDIUM (P3)** | غياب اختبارات الواجهة (`vitest`) و`npm audit` في CI، وعدم وجود فحص استيراد Python واختبارات تراجع للـ Vintage/Security/Backtest Integrity. | لا يكشف CI أعطال الواجهة أو تراجعات الحوكمة والأمان قبل الدمج. | إضافة حزمة اختبار Frontend خفيفة متوافقة مع Termux وتشغيل كامل مصفوفة الفحوص في `.github/workflows/ci.yml`. | تشغيل CI محلياً والتحقق من نجاح جميع الاختبارات الجديدة والقديمة. |

---

## 5. حالة الاختبارات المرجعية الحالية (Baseline Verification — Read-Only)

- **Backend (`pytest -v`):** تم التشغيل بتاريخ التدقيق ونجح `15 passed` (`test_governance_and_api.py`, `test_phase3_engines.py`, `test_phase4_auth_and_ingestion.py`, `test_phase5_6_7.py`).  
  *تنبيه منهجي:* هذه الاختبارات الـ 15 تختبر السلوك الحالي (بما فيه سلوك التعديل في المكان في Batch 1 واعتبار عتبات `30d` كـ `validated` في Batch 2)؛ لذا فإن نجاحها لا يعني صحة المنهجية البحثية، بل يؤكد فقط تطابق الشيفرة الحالية مع سلوكها السابق.
- **Frontend (`tsc -b --noEmit`):** `0` أخطاء، مع غياب اختبارات الوحدات والمكونات (`0` frontend test files).

---

## 6. قرار التوقف (BATCH 0 Gate)

وفقاً لقواعد **BATCH 0**:
- لم يتم تعديل أي ملف قائم في المستودع.
- لم يتم تنفيذ أي عملية Git مغيرة للحالة (`commit`, `push`, `reset`, `checkout`, `merge`).
- تم الاقتصار على فحص المستودع وإنشاء هذا التقرير فقط (`docs/reports/repository-integrity-audit.md`).

**بانتظار موافقة الباحث الرئيسي الصريحة قبل الانتقال إلى BATCH 1 — Data Vintage Integrity.**
