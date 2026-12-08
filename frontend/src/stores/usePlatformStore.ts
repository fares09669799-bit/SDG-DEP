import { create } from 'zustand';
import type { Locale, ThemeMode, UserRoleContext } from '../types/domain';

export type DataSourceMode = 'mock' | 'api';

export interface AuthUserSession {
  email: string;
  fullName: string;
  role: UserRoleContext;
}

interface PlatformState {
  locale: Locale;
  theme: ThemeMode;
  roleContext: UserRoleContext;
  authToken: string | null;
  authUser: AuthUserSession | null;
  authNotice: string | null;
  activeVintage: string;
  dataSourceMode: DataSourceMode;
  backendReachable: boolean;
  sidebarCollapsed: boolean;
  mobileDrawerOpen: boolean;
  setLocale: (locale: Locale) => void;
  toggleLocale: () => void;
  setTheme: (theme: ThemeMode) => void;
  toggleTheme: () => void;
  setRoleContext: (role: UserRoleContext) => void;
  setAuthSession: (token: string, user: AuthUserSession) => void;
  clearAuthSession: (notice?: string | null) => void;
  setAuthNotice: (notice: string | null) => void;
  setActiveVintage: (vintage: string) => void;
  setDataSourceMode: (mode: DataSourceMode) => void;
  setBackendReachable: (reachable: boolean) => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setMobileDrawerOpen: (open: boolean) => void;
}

function applyDocumentPreferences(locale: Locale, theme: ThemeMode): void {
  if (typeof document === 'undefined') return;
  const root = document.documentElement;
  root.lang = locale;
  root.dir = locale === 'ar' ? 'rtl' : 'ltr';
  if (theme === 'dark') {
    root.classList.add('dark');
  } else {
    root.classList.remove('dark');
  }
}

const initialMode: DataSourceMode =
  import.meta.env.VITE_DATA_SOURCE_MODE === 'api' ? 'api' : 'mock';

export const usePlatformStore = create<PlatformState>((set, get) => {
  applyDocumentPreferences('ar', 'light');

  return {
    locale: 'ar',
    theme: 'light',
    roleContext: 'viewer',
    authToken: null,
    authUser: null,
    authNotice: null,
    activeVintage: 'VINTAGE-DEMO-2026-12-08',
    dataSourceMode: initialMode,
    backendReachable: false,
    sidebarCollapsed: false,
    mobileDrawerOpen: false,

    setLocale: (locale) => {
      applyDocumentPreferences(locale, get().theme);
      set({ locale });
    },

    toggleLocale: () => {
      const next: Locale = get().locale === 'ar' ? 'en' : 'ar';
      applyDocumentPreferences(next, get().theme);
      set({ locale: next });
    },

    setTheme: (theme) => {
      applyDocumentPreferences(get().locale, theme);
      set({ theme });
    },

    toggleTheme: () => {
      const next: ThemeMode = get().theme === 'light' ? 'dark' : 'light';
      applyDocumentPreferences(get().locale, next);
      set({ theme: next });
    },

    setRoleContext: (roleContext) => {
      if (get().authUser) return;
      set({ roleContext });
    },
    setAuthSession: (authToken, authUser) =>
      set({ authToken, authUser, roleContext: authUser.role, authNotice: null }),
    clearAuthSession: (notice = null) =>
      set({ authToken: null, authUser: null, roleContext: 'viewer', authNotice: notice }),
    setAuthNotice: (authNotice) => set({ authNotice }),
    setActiveVintage: (activeVintage) => set({ activeVintage }),
    setDataSourceMode: (dataSourceMode) => set({ dataSourceMode }),
    setBackendReachable: (backendReachable) => set({ backendReachable }),
    setSidebarCollapsed: (sidebarCollapsed) => set({ sidebarCollapsed }),
    setMobileDrawerOpen: (mobileDrawerOpen) => set({ mobileDrawerOpen }),
  };
});
