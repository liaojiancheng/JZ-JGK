import React, { useState, useEffect, useCallback } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Tabs, Dropdown, Breadcrumb, Avatar, theme } from 'antd';
import {
  DashboardOutlined, InboxOutlined, DollarOutlined, LinkOutlined,
  AlertOutlined, ImportOutlined, LineChartOutlined, UserOutlined,
  SettingOutlined, MenuFoldOutlined, MenuUnfoldOutlined, LogoutOutlined,
} from '@ant-design/icons';
import { getMe } from '../api/client';

const { Header, Sider, Content } = Layout;

const menuItems = [
  { key: '/', icon: <DashboardOutlined />, label: '首页', group: '导航' },
  { key: 'group1', label: '采购管理', type: 'group' as const },
  { key: '/materials', icon: <InboxOutlined />, label: '物资列表' },
  { key: '/pricing', icon: <DollarOutlined />, label: '核价模型' },
  { key: '/match', icon: <LinkOutlined />, label: '智能匹配' },
  { key: '/alerts', icon: <AlertOutlined />, label: '预警中心' },
  { key: '/import', icon: <ImportOutlined />, label: '数据导入' },
  { key: 'group2', label: '系统管理', type: 'group' as const },
  { key: '/raw-materials', icon: <LineChartOutlined />, label: '原料指数' },
  { key: '/users', icon: <UserOutlined />, label: '用户管理' },
  { key: '/logs', icon: <SettingOutlined />, label: '操作日志' },
  { key: '/system', icon: <SettingOutlined />, label: '系统配置' },
];

const menuLabelMap: Record<string, string> = {};
menuItems.filter(m => m.key && m.type !== 'group').forEach(m => { menuLabelMap[m.key] = m.label as string; });

const AdminLayout: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const [tabs, setTabs] = useState<{ key: string; label: string }[]>([{ key: '/', label: '首页' }]);
  const [userName, setUserName] = useState('');
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    getMe().then(d => setUserName(d.username)).catch(() => {});
    // eslint-disable-next-line
  }, []);

  const onMenuClick = useCallback(({ key }: { key: string }) => {
    const label = menuLabelMap[key] || key;
    setTabs(prev => {
      if (prev.find(t => t.key === key)) return prev;
      return [...prev, { key, label }];
    });
    navigate(key);
  }, [navigate]);

  const currentKey = location.pathname === '/' ? '/' : location.pathname;

  useEffect(() => {
    const label = menuLabelMap[currentKey] || currentKey;
    setTabs(prev => {
      if (prev.find(t => t.key === currentKey)) return prev;
      return [...prev, { key: currentKey, label }];
    });
  }, [currentKey]);

  const removeTab = (key: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const newTabs = tabs.filter(t => t.key !== key);
    setTabs(newTabs);
    if (currentKey === key && newTabs.length) {
      navigate(newTabs[newTabs.length - 1].key);
    }
  };

  const doLogout = () => {
    localStorage.clear();
    navigate('/login');
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider trigger={null} collapsible collapsed={collapsed} theme="dark" width={220}>
        <div style={{ height: 64, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontSize: collapsed ? 20 : 18, fontWeight: 600 }}>
          {collapsed ? '📦' : '📦 采购管控平台'}
        </div>
        <Menu theme="dark" mode="inline" selectedKeys={[currentKey]} items={menuItems} onClick={onMenuClick} />
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', padding: '0 16px', display: 'flex', alignItems: 'center', borderBottom: '1px solid #f0f0f0' }}>
          {React.createElement(collapsed ? MenuUnfoldOutlined : MenuFoldOutlined, {
            onClick: () => setCollapsed(!collapsed),
            style: { fontSize: 18, cursor: 'pointer', marginRight: 16 },
          })}
          <Breadcrumb items={[
            { title: '首页' }, { title: menuLabelMap[currentKey] || '页面' }
          ]} style={{ flex: 1 }} />
          <Dropdown menu={{ items: [{ key: 'logout', icon: <LogoutOutlined />, label: '退出登录', onClick: doLogout }] }}>
            <div style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Avatar size={28} icon={<UserOutlined />} />
              <span>{userName || 'admin'}</span>
            </div>
          </Dropdown>
        </Header>
        <Tabs
          activeKey={currentKey}
          type="editable-card"
          hideAdd
          onEdit={(key, action) => {
            if (action === 'remove' && key !== '/') {
              const newTabs = tabs.filter(t => t.key !== key);
              setTabs(newTabs);
              if (currentKey === key) navigate(newTabs[newTabs.length - 1].key);
            }
          }}
          onChange={(key) => navigate(key)}
          items={tabs.filter(t => t.key !== '/').map(t => ({ key: t.key, label: t.label, closable: true }))}
          style={{ background: '#fff', marginBottom: 0, paddingLeft: 12 }}
        />
        <Content style={{ margin: 16, padding: 24, background: '#fff', borderRadius: 8, minHeight: 360 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
};

export default AdminLayout;
