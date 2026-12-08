import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { API_CONFIG, probeBackendHealth } from '../services/api/client';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { UserRoleContext } from '../types/domain';

export function SettingsPage() {
  const { t, i18n } = useTranslation();
  const {
    locale,
    theme,
    roleContext,
    dataSourceMode,
    backendReachable,
    setLocale,
    setTheme,
    setRoleContext,
    setDataSourceMode,
  } = usePlatformStore();
  const [probing, setProbing] = useState(false);

  const handleProbeAndSwitch = async (mode: 'mock' | 'api') => {
    setDataSourceMode(mode);
    if (mode === 'api') {
      setProbing(true);
      await probeBackendHealth();
      setProbing(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title={t('settings.title')} subtitle={t('settings.subtitle')} />

      <div className="grid gap-6 md:grid-cols-2">
        <Panel title="Interface & Localization" provenance="Supports Arabic RTL and English LTR">
          <div className="space-y-4 text-xs">
            <div className="flex items-center justify-between">
              <span>Language & Direction</span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setLocale('ar');
                    void i18n.changeLanguage('ar');
                  }}
                  className={`rounded border px-3 py-1 font-medium ${
                    locale === 'ar'
                      ? 'border-brand bg-brand text-white dark:border-brand-dark dark:bg-brand-dark dark:text-canvas-dark'
                      : 'border-border-light dark:border-border-dark'
                  }`}
                >
                  العربية (RTL)
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setLocale('en');
                    void i18n.changeLanguage('en');
                  }}
                  className={`rounded border px-3 py-1 font-medium ${
                    locale === 'en'
                      ? 'border-brand bg-brand text-white dark:border-brand-dark dark:bg-brand-dark dark:text-canvas-dark'
                      : 'border-border-light dark:border-border-dark'
                  }`}
                >
                  English (LTR)
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <span>Theme Mode</span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setTheme('light')}
                  className={`rounded border px-3 py-1 font-medium ${
                    theme === 'light'
                      ? 'border-brand bg-brand text-white'
                      : 'border-border-light dark:border-border-dark'
                  }`}
                >
                  {t('common.themeLight')}
                </button>
                <button
                  type="button"
                  onClick={() => setTheme('dark')}
                  className={`rounded border px-3 py-1 font-medium ${
                    theme === 'dark'
                      ? 'border-brand-dark bg-brand-dark text-canvas-dark'
                      : 'border-border-light dark:border-border-dark'
                  }`}
                >
                  {t('common.themeDark')}
                </button>
              </div>
            </div>
          </div>
        </Panel>

        <Panel
          title="UX Role Preview Context"
          provenance="Sent via X-SDG-Role governance header in FastAPI mode"
        >
          <div className="space-y-3 text-xs">
            <p className="text-muted-light dark:text-muted-dark">
              Select a role context to preview UX & server-side RBAC rules defined in{' '}
              <code className="font-mono">docs/rbac-and-audit-governance.md</code>:
            </p>
            <select
              value={roleContext}
              onChange={(e) => setRoleContext(e.target.value as UserRoleContext)}
              className="w-full rounded border border-border-light bg-canvas-light px-3 py-2 text-xs font-medium dark:border-border-dark dark:bg-canvas-dark"
            >
              <option value="principal">{t('common.roles.principal')}</option>
              <option value="analyst">{t('common.roles.analyst')}</option>
              <option value="viewer">{t('common.roles.viewer')}</option>
            </select>
          </div>
        </Panel>

        <Panel
          className="md:col-span-2"
          title="Phase 2 Data Source Mode (Mock vs FastAPI Backend)"
          provenance={`API Target: ${API_CONFIG.baseUrl}`}
          action={
            <StatusBadge
              label={
                probing
                  ? 'Checking...'
                  : dataSourceMode === 'api'
                    ? backendReachable
                      ? 'FastAPI Connected'
                      : 'FastAPI Unreachable'
                    : 'Local Mock Mode'
              }
              tone={
                dataSourceMode === 'api'
                  ? backendReachable
                    ? 'success'
                    : 'danger'
                  : 'neutral'
              }
            />
          }
        >
          <div className="flex flex-wrap items-center justify-between gap-4 text-xs">
            <p className="max-w-2xl text-muted-light dark:text-muted-dark">
              Toggle between isolated local mock data and the Phase 2 FastAPI persistence service.
              Even in FastAPI mode, seeded records remain explicitly labeled DEMO.
            </p>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => void handleProbeAndSwitch('mock')}
                className={`rounded border px-3 py-1.5 font-medium ${
                  dataSourceMode === 'mock'
                    ? 'border-brand bg-brand text-white dark:border-brand-dark dark:bg-brand-dark dark:text-canvas-dark'
                    : 'border-border-light dark:border-border-dark'
                }`}
              >
                Local Mock Service
              </button>
              <button
                type="button"
                onClick={() => void handleProbeAndSwitch('api')}
                className={`rounded border px-3 py-1.5 font-medium ${
                  dataSourceMode === 'api'
                    ? 'border-brand bg-brand text-white dark:border-brand-dark dark:bg-brand-dark dark:text-canvas-dark'
                    : 'border-border-light dark:border-border-dark'
                }`}
              >
                Phase 2 FastAPI Backend
              </button>
            </div>
          </div>
        </Panel>
      </div>
    </div>
  );
}
