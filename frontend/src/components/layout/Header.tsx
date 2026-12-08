import { Globe, Menu, Moon, Sun } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { usePlatformStore } from '../../stores/usePlatformStore';
import type { UserRoleContext } from '../../types/domain';

export function Header() {
  const { t, i18n } = useTranslation();
  const {
    locale,
    theme,
    roleContext,
    authUser,
    authNotice,
    activeVintage,
    toggleTheme,
    setLocale,
    setRoleContext,
    setActiveVintage,
    setMobileDrawerOpen,
  } = usePlatformStore();

  const handleLanguageToggle = () => {
    const next = locale === 'ar' ? 'en' : 'ar';
    setLocale(next);
    void i18n.changeLanguage(next);
  };

  return (
    <header className="sticky top-0 z-30 border-b border-border-light bg-surface-light/95 px-4 py-2.5 backdrop-blur dark:border-border-dark dark:bg-surface-dark/95">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => setMobileDrawerOpen(true)}
            aria-label="Open navigation menu"
            className="rounded border border-border-light p-1.5 text-ink-light hover:bg-subtle-light dark:border-border-dark dark:text-ink-dark dark:hover:bg-subtle-dark lg:hidden"
          >
            <Menu className="h-5 w-5" />
          </button>

          <div className="hidden sm:block">
            <div className="text-xs font-semibold text-ink-light dark:text-ink-dark">
              {t('common.appFullName')}
            </div>
            <div className="text-[11px] text-muted-light dark:text-muted-dark">
              {t('common.demoBadge')}
            </div>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Active Data Vintage Selector */}
          <label className="flex items-center gap-1.5 text-xs">
            <span className="hidden text-muted-light dark:text-muted-dark md:inline">
              {t('common.vintageLabel')}:
            </span>
            <select
              value={activeVintage}
              onChange={(e) => setActiveVintage(e.target.value)}
              dir="ltr"
              className="rounded border border-border-light bg-canvas-light px-2 py-1 font-mono text-xs text-ink-light dark:border-border-dark dark:bg-canvas-dark dark:text-ink-dark"
            >
              <option value="VINTAGE-DEMO-2026-12-08">VINTAGE-DEMO-2026-12-08</option>
              <option value="VINTAGE-DEMO-2026-12-01">VINTAGE-DEMO-2026-12-01</option>
            </select>
          </label>

          {/* UX Role Preview Context Switcher (disabled when authenticated via JWT) */}
          <select
            aria-label={t('common.roleContext')}
            value={roleContext}
            disabled={Boolean(authUser)}
            title={
              authUser
                ? `Authenticated via JWT (${authUser.role})`
                : t('common.roleContext')
            }
            onChange={(e) => setRoleContext(e.target.value as UserRoleContext)}
            className="rounded border border-border-light bg-canvas-light px-2 py-1 text-xs font-medium text-ink-light disabled:cursor-not-allowed disabled:opacity-60 dark:border-border-dark dark:bg-canvas-dark dark:text-ink-dark"
          >
            <option value="principal">{t('common.roles.principal')}</option>
            <option value="analyst">{t('common.roles.analyst')}</option>
            <option value="viewer">{t('common.roles.viewer')}</option>
          </select>

          {authNotice ? (
            <span className="rounded border border-amber-500/50 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
              {authNotice}
            </span>
          ) : null}

          {/* Language RTL/LTR Switcher */}
          <button
            type="button"
            onClick={handleLanguageToggle}
            className="inline-flex items-center gap-1.5 rounded border border-border-light bg-canvas-light px-2.5 py-1 text-xs font-medium text-ink-light hover:bg-subtle-light dark:border-border-dark dark:bg-canvas-dark dark:text-ink-dark dark:hover:bg-subtle-dark"
          >
            <Globe className="h-3.5 w-3.5" />
            <span>{t('common.langSwitch')}</span>
          </button>

          {/* Theme Light/Dark Switcher */}
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={theme === 'light' ? t('common.themeDark') : t('common.themeLight')}
            className="inline-flex items-center gap-1.5 rounded border border-border-light bg-canvas-light px-2.5 py-1 text-xs font-medium text-ink-light hover:bg-subtle-light dark:border-border-dark dark:bg-canvas-dark dark:text-ink-dark dark:hover:bg-subtle-dark"
          >
            {theme === 'light' ? <Moon className="h-3.5 w-3.5" /> : <Sun className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">
              {theme === 'light' ? t('common.themeDark') : t('common.themeLight')}
            </span>
          </button>
        </div>
      </div>
    </header>
  );
}
