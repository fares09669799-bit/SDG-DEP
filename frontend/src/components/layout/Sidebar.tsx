import {
  Activity,
  CheckSquare,
  Database,
  FileCheck2,
  FileText,
  FlaskConical,
  GitBranch,
  Layers,
  LayoutDashboard,
  Scale,
  Settings,
  ShieldAlert,
  SlidersHorizontal,
  X,
} from 'lucide-react';
import type { ComponentType } from 'react';
import { useTranslation } from 'react-i18next';
import { NavLink } from 'react-router-dom';
import { usePlatformStore } from '../../stores/usePlatformStore';

interface NavItem {
  to: string;
  labelKey: string;
  icon: ComponentType<{ className?: string }>;
  end?: boolean;
}

interface NavGroup {
  groupKey: string;
  items: NavItem[];
}

const NAV_GROUPS: NavGroup[] = [
  {
    groupKey: 'nav.groups.overview',
    items: [
      { to: '/dashboard', labelKey: 'nav.items.dashboard', icon: LayoutDashboard },
    ],
  },
  {
    groupKey: 'nav.groups.data',
    items: [
      { to: '/data', labelKey: 'nav.items.dataCenter', icon: Database, end: true },
      { to: '/data/quality', labelKey: 'nav.items.dataQuality', icon: ShieldAlert },
    ],
  },
  {
    groupKey: 'nav.groups.economics',
    items: [
      { to: '/economics', labelKey: 'nav.items.economics', icon: Activity },
      { to: '/regimes', labelKey: 'nav.items.regimes', icon: SlidersHorizontal },
    ],
  },
  {
    groupKey: 'nav.groups.modeling',
    items: [
      { to: '/aam', labelKey: 'nav.items.aam', icon: Scale, end: true },
      { to: '/aam/registry', labelKey: 'nav.items.registry', icon: Layers },
      { to: '/training', labelKey: 'nav.items.training', icon: FlaskConical },
    ],
  },
  {
    groupKey: 'nav.groups.forecasting',
    items: [
      { to: '/predictions', labelKey: 'nav.items.predictions', icon: GitBranch },
      { to: '/reports', labelKey: 'nav.items.reports', icon: FileText },
    ],
  },
  {
    groupKey: 'nav.groups.governance',
    items: [
      { to: '/approvals', labelKey: 'nav.items.approvals', icon: CheckSquare },
      { to: '/audit', labelKey: 'nav.items.audit', icon: FileCheck2 },
      { to: '/settings', labelKey: 'nav.items.settings', icon: Settings },
    ],
  },
];

function SidebarContent({ onNavigate }: { onNavigate?: () => void }) {
  const { t } = useTranslation();
  const roleContext = usePlatformStore((s) => s.roleContext);

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-border-light px-4 py-3.5 dark:border-border-dark">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded bg-brand text-xs font-bold text-white dark:bg-brand-dark dark:text-canvas-dark">
            SDG
          </div>
          <div>
            <div className="text-sm font-bold leading-tight text-ink-light dark:text-ink-dark">
              {t('common.appName')}
            </div>
            <div className="text-[10px] text-muted-light dark:text-muted-dark">
              Observatory v0.1
            </div>
          </div>
        </div>
        {onNavigate ? (
          <button
            type="button"
            onClick={onNavigate}
            aria-label="Close navigation"
            className="rounded p-1 text-muted-light hover:bg-subtle-light dark:text-muted-dark dark:hover:bg-subtle-dark lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        ) : null}
      </div>

      <nav className="flex-1 space-y-4 overflow-y-auto px-3 py-4" aria-label="Primary Navigation">
        {NAV_GROUPS.map((group) => {
          const visibleItems = group.items.filter((item) => {
            if (roleContext === 'viewer' && item.to === '/training') {
              return false;
            }
            return true;
          });

          if (visibleItems.length === 0) return null;

          return (
            <div key={group.groupKey} className="space-y-1">
              <div className="px-2 text-[11px] font-semibold uppercase tracking-wider text-muted-light dark:text-muted-dark">
                {t(group.groupKey)}
              </div>
              {visibleItems.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.end}
                    onClick={onNavigate}
                    className={({ isActive }) =>
                      `flex items-center gap-2.5 rounded px-2.5 py-2 text-xs font-medium transition-colors ${
                        isActive
                          ? 'bg-brand text-white dark:bg-brand-dark/20 dark:text-brand-dark'
                          : 'text-ink-light hover:bg-subtle-light dark:text-ink-dark dark:hover:bg-subtle-dark'
                      }`
                    }
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span className="truncate">{t(item.labelKey)}</span>
                  </NavLink>
                );
              })}
            </div>
          );
        })}
      </nav>

      <div className="border-t border-border-light p-3 text-[11px] text-muted-light dark:border-border-dark dark:text-muted-dark">
        <div className="flex items-center gap-1.5 font-medium">
          <SlidersHorizontal className="h-3.5 w-3.5" />
          <span>{t('common.roleContext')}:</span>
        </div>
        <div className="mt-1 font-semibold text-ink-light dark:text-ink-dark">
          {t(`common.roles.${roleContext}`)}
        </div>
      </div>
    </div>
  );
}

export function Sidebar() {
  const mobileDrawerOpen = usePlatformStore((s) => s.mobileDrawerOpen);
  const setMobileDrawerOpen = usePlatformStore((s) => s.setMobileDrawerOpen);

  return (
    <>
      {/* Desktop persistent sidebar */}
      <aside className="hidden w-64 shrink-0 border-e border-border-light bg-surface-light dark:border-border-dark dark:bg-surface-dark lg:block">
        <SidebarContent />
      </aside>

      {/* Mobile responsive drawer */}
      {mobileDrawerOpen ? (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-black/45"
            onClick={() => setMobileDrawerOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative z-10 w-72 max-w-[85vw] border-e border-border-light bg-surface-light dark:border-border-dark dark:bg-surface-dark">
            <SidebarContent onNavigate={() => setMobileDrawerOpen(false)} />
          </aside>
        </div>
      ) : null}
    </>
  );
}
