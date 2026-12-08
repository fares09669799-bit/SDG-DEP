import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { PageHeader } from '../components/common/PageHeader';
import { Panel } from '../components/common/Panel';
import { StatusBadge } from '../components/common/StatusBadge';
import { API_CONFIG, probeBackendHealth } from '../services/api/client';
import { researchGateway } from '../services/researchGateway';
import { usePlatformStore } from '../stores/usePlatformStore';
import type { UserRoleContext } from '../types/domain';

export function SettingsPage() {
  const { t, i18n } = useTranslation();
  const {
    locale,
    theme,
    roleContext,
    authUser,
    authNotice,
    dataSourceMode,
    backendReachable,
    setLocale,
    setTheme,
    setRoleContext,
    setAuthSession,
    clearAuthSession,
    setDataSourceMode,
  } = usePlatformStore();
  const [probing, setProbing] = useState(false);
  const [email, setEmail] = useState('principal@sdg-dep.local');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);

  const { data: supabaseStatus } = useQuery({
    queryKey: ['supabase-status', dataSourceMode, roleContext],
    queryFn: () => researchGateway.getSupabaseStatus(),
    enabled: dataSourceMode === 'mock' || roleContext === 'principal',
  });

  const loginMutation = useMutation({
    mutationFn: () => researchGateway.loginResearcher({ email, password }),
    onSuccess: (res) => {
      setAuthError(null);
      setAuthSession(res.accessToken, {
        email: res.user.email,
        fullName: res.user.fullName,
        role: res.user.role,
      });
      setPassword('');
    },
    onError: (err: Error) => {
      setAuthError(err.message);
    },
  });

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
          provenance="Used in local dev mode when AUTH_REQUIRED=false"
        >
          <div className="space-y-3 text-xs">
            <p className="text-muted-light dark:text-muted-dark">
              Select a role context to preview UX & server-side RBAC rules defined in{' '}
              <code className="font-mono">docs/rbac-and-audit-governance.md</code>:
            </p>
            <select
              value={roleContext}
              disabled={Boolean(authUser)}
              onChange={(e) => setRoleContext(e.target.value as UserRoleContext)}
              className="w-full rounded border border-border-light bg-canvas-light px-3 py-2 text-xs font-medium disabled:opacity-60 dark:border-border-dark dark:bg-canvas-dark"
            >
              <option value="principal">{t('common.roles.principal')}</option>
              <option value="analyst">{t('common.roles.analyst')}</option>
              <option value="viewer">{t('common.roles.viewer')}</option>
            </select>
            {authUser ? (
              <p className="text-[11px] text-emerald-700 dark:text-emerald-300">
                Role is enforced by signed HS256 JWT for {authUser.email}.
              </p>
            ) : null}
          </div>
        </Panel>

        <Panel
          title="Data Source Mode (Mock vs FastAPI Backend)"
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
          <div className="space-y-3 text-xs">
            <p className="text-muted-light dark:text-muted-dark">
              Toggle between isolated local mock data and the FastAPI persistence service.
            </p>
            <div className="flex flex-wrap gap-2">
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

        {/* Phase 4 Cryptographic JWT Session */}
        <Panel
          title="Cryptographic JWT Session (Phase 4)"
          provenance="PBKDF2-HMAC-SHA256 + HS256 signed JWT (/api/v1/auth/login)"
          action={
            <StatusBadge
              label={authUser ? `JWT Active (${authUser.role})` : 'Unauthenticated'}
              tone={authUser ? 'success' : 'neutral'}
            />
          }
        >
          {authUser ? (
            <div className="space-y-3 text-xs">
              <div>
                Signed in as <span className="font-mono font-semibold">{authUser.email}</span> (
                {authUser.fullName})
              </div>
              <button
                type="button"
                onClick={() => clearAuthSession()}
                className="rounded border border-border-light px-3 py-1.5 font-medium hover:bg-subtle-light dark:border-border-dark dark:hover:bg-subtle-dark"
              >
                Sign Out
              </button>
            </div>
          ) : (
            <div className="space-y-3 text-xs">
              {authError || authNotice ? (
                <div className="rounded border border-rose-400 bg-rose-50 px-2.5 py-1.5 text-rose-900 dark:bg-rose-950/40 dark:text-rose-200">
                  {authError ?? authNotice}
                </div>
              ) : null}
              <div className="grid gap-2 sm:grid-cols-2">
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="principal@sdg-dep.local"
                  className="rounded border border-border-light bg-canvas-light px-2.5 py-1.5 font-mono dark:border-border-dark dark:bg-canvas-dark"
                />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Password"
                  className="rounded border border-border-light bg-canvas-light px-2.5 py-1.5 font-mono dark:border-border-dark dark:bg-canvas-dark"
                />
              </div>
              <button
                type="button"
                disabled={dataSourceMode !== 'api' || loginMutation.isPending || !password}
                onClick={() => loginMutation.mutate()}
                className="rounded bg-brand px-3 py-1.5 font-medium text-white disabled:opacity-50 dark:bg-brand-dark dark:text-canvas-dark"
              >
                {loginMutation.isPending ? 'Verifying...' : 'Sign In (JWT)'}
              </button>
            </div>
          )}
        </Panel>

        <Panel
          className="md:col-span-2"
          title="Supabase Multi-Schema Project Alignment (Phase 6)"
          provenance="docs/supabase-schema-alignment.md — No private keys exposed"
          action={
            <StatusBadge
              label={supabaseStatus?.configured ? 'Supabase Env Configured' : 'Local SQLite Active'}
              tone={supabaseStatus?.configured ? 'success' : 'info'}
            />
          }
        >
          {supabaseStatus ? (
            <div className="grid gap-3 text-xs sm:grid-cols-3">
              <div>
                <div className="text-muted-light dark:text-muted-dark">Project Ref</div>
                <div className="font-mono font-semibold">{supabaseStatus.projectRef}</div>
              </div>
              <div>
                <div className="text-muted-light dark:text-muted-dark">Active Engine</div>
                <div className="font-mono font-semibold uppercase">
                  {supabaseStatus.databaseEngine}
                </div>
              </div>
              <div>
                <div className="text-muted-light dark:text-muted-dark">Aligned Schemas</div>
                <div className="font-mono text-[11px]">
                  {supabaseStatus.alignedSchemas.join(', ')}
                </div>
              </div>
            </div>
          ) : null}
        </Panel>
      </div>
    </div>
  );
}
