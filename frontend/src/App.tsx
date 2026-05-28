import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import AdminLayout from './layouts/AdminLayout';
import LoginPage from './pages/login';
import Dashboard from './pages/dashboard';
import MaterialsList from './pages/materials/List';
import PricingModel from './pages/pricing';
import MatchEngine from './pages/match';
import AlertCenter from './pages/alerts';
import DataImport from './pages/import';
import RawMaterials from './pages/system/RawMaterials';
import UserManage from './pages/system/Users';
import OperationLog from './pages/system/OperationLog';
import SystemConfig from './pages/system/Config';

const PrivateRoute = ({ children }: { children: React.ReactNode }) => {
  const token = localStorage.getItem('token');
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

const App: React.FC = () => (
  <ConfigProvider locale={zhCN} theme={{ token: { colorPrimary: '#1890ff', borderRadius: 6 } }}>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<PrivateRoute><AdminLayout /></PrivateRoute>}>
          <Route index element={<Dashboard />} />
          <Route path="materials" element={<MaterialsList />} />
          <Route path="pricing" element={<PricingModel />} />
          <Route path="match" element={<MatchEngine />} />
          <Route path="alerts" element={<AlertCenter />} />
          <Route path="import" element={<DataImport />} />
          <Route path="raw-materials" element={<RawMaterials />} />
          <Route path="users" element={<UserManage />} />
          <Route path="logs" element={<OperationLog />} />
          <Route path="system" element={<SystemConfig />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </ConfigProvider>
);

export default App;
