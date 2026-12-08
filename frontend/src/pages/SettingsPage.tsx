import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { UserRoleContext } from '../types/domain';

export function SettingsPage() {
  const { t, i18n } = useTranslation();
  const { locale, theme, roleContext, setLocale, setTheme, setRoleContext } = usePlatformStore();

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
          title="UX Role Preview Context (Phase 1)"
          provenance="Authentication is deferred to future backend phase — no fake auth"
        >
          <div className="space-y-3 text-xs">
            <p className="text-muted-light dark:text-muted-dark">
              Select a role context to preview UX visibility rules defined in{' '}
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
      </div>
    </div>
  );
}
