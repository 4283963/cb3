import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout, Menu, theme } from 'antd'
import {
  DashboardOutlined,
  SettingOutlined,
} from '@ant-design/icons'
import { Link, useLocation } from 'react-router-dom'
import EfficiencyDashboard from './pages/EfficiencyDashboard'
import WeightConfig from './pages/WeightConfig'

const { Header, Content, Sider } = Layout

function App() {
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken()

  const location = useLocation()

  const menuItems = [
    {
      key: '/dashboard/efficiency',
      icon: <DashboardOutlined />,
      label: <Link to="/dashboard/efficiency">团队卷王看板</Link>,
    },
    {
      key: '/settings/weights',
      icon: <SettingOutlined />,
      label: <Link to="/settings/weights">权重配置</Link>,
    },
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header
        style={{
          display: 'flex',
          alignItems: 'center',
          background: '#001529',
          padding: '0 24px',
        }}
      >
        <div style={{ color: 'white', fontSize: '20px', fontWeight: 'bold' }}>
          🏆 研发效能统计系统
        </div>
      </Header>
      <Layout>
        <Sider width={200} style={{ background: colorBgContainer }}>
          <Menu
            mode="inline"
            selectedKeys={[location.pathname]}
            style={{ height: '100%', borderRight: 0 }}
            items={menuItems}
          />
        </Sider>
        <Layout style={{ padding: '24px' }}>
          <Content
            style={{
              padding: 24,
              margin: 0,
              minHeight: 280,
              background: colorBgContainer,
              borderRadius: borderRadiusLG,
            }}
          >
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard/efficiency" replace />} />
              <Route path="/dashboard/efficiency" element={<EfficiencyDashboard />} />
              <Route path="/settings/weights" element={<WeightConfig />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </Layout>
  )
}

export default App
