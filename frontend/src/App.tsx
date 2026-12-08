import { Navigate, Route, Routes } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';
import { AAMControlPage } from './pages/AAMControlPage';
import { ApprovalCenterPage } from './pages/ApprovalCenterPage';
import { AuditCenterPage } from './pages/AuditCenterPage';
import { DashboardPage } from './pages/DashboardPage';
import { DataCenterPage } from './pages/DataCenterPage';
import { DataQualityPage } from './pages/DataQualityPage';
import { EconomicIntelligencePage } from './pages/EconomicIntelligencePage';
import { ModelRegistryPage } from './pages/ModelRegistryPage';
import { PredictionCenterPage } from './pages/PredictionCenterPage';
import { RegimeDetectionPage } from './pages/RegimeDetectionPage';
import { ResearchReportsPage } from './pages/ResearchReportsPage';
import { SettingsPage } from './pages/SettingsPage';
import { TrainingExperimentsPage } from './pages/TrainingExperimentsPage';

export function App() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/data" element={<DataCenterPage />} />
        <Route path="/data/quality" element={<DataQualityPage />} />
        <Route path="/economics" element={<EconomicIntelligencePage />} />
        <Route path="/aam" element={<AAMControlPage />} />
        <Route path="/aam/registry" element={<ModelRegistryPage />} />
        <Route path="/predictions" element={<PredictionCenterPage />} />
        <Route path="/regimes" element={<RegimeDetectionPage />} />
        <Route path="/training" element={<TrainingExperimentsPage />} />
        <Route path="/approvals" element={<ApprovalCenterPage />} />
        <Route path="/audit" element={<AuditCenterPage />} />
        <Route path="/reports" element={<ResearchReportsPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </AppLayout>
  );
}

export default App;
