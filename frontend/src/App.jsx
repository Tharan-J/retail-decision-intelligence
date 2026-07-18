// App.jsx
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import Home from './pages/Home';
import CustomerIntelligence from './pages/CustomerIntelligence';
import VideoIntelligence from './pages/VideoIntelligence';
import JourneyExplorer from './pages/JourneyExplorer';
import BehindIntelligence from './pages/BehindIntelligence';
import BusinessImpact from './pages/BusinessImpact';
import { LayoutDashboard, FileVideo, History, Cpu, BarChart3, Home as HomeIcon } from 'lucide-react';

function Navigation() {
  const location = useLocation();
  const isActive = (path) => {
    if (path === '/' && location.pathname === '/') return true;
    if (path !== '/' && location.pathname.startsWith(path)) return true;
    return false;
  };

  return (
    <nav className="nav">
      <div className="nav-inner">
        <Link to="/" className="nav-brand">
          <span className="nav-brand-name">Black</span>
          <span className="nav-brand-tag">Intelligence</span>
        </Link>
        
        <ul className="nav-links">
          <li>
            <Link to="/" className={isActive('/') ? 'active' : ''}>
              <HomeIcon size={15} />
              Home
            </Link>
          </li>
          <li>
            <Link to="/dashboard" className={isActive('/dashboard') ? 'active' : ''}>
              <LayoutDashboard size={15} />
              Dashboard
            </Link>
          </li>
          <li>
            <Link to="/analyze" className={isActive('/analyze') ? 'active' : ''}>
              <FileVideo size={15} />
              Video Analyzer
            </Link>
          </li>
          <li>
            <Link to="/sessions" className={isActive('/sessions') ? 'active' : ''}>
              <History size={15} />
              Session History
            </Link>
          </li>
          <li>
            <Link to="/behind" className={isActive('/behind') ? 'active' : ''}>
              <Cpu size={15} />
              Behind Intelligence
            </Link>
          </li>
          <li>
            <Link to="/impact" className={isActive('/impact') ? 'active' : ''}>
              <BarChart3 size={15} />
              Business Impact
            </Link>
          </li>
        </ul>

        <Link to="/analyze" className="nav-cta">
          Analyze CCTV
        </Link>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <div className="app-shell">
        <Navigation />
        <main className="page">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/dashboard" element={<CustomerIntelligence />} />
            <Route path="/analyze" element={<VideoIntelligence />} />
            <Route path="/sessions" element={<JourneyExplorer />} />
            <Route path="/behind" element={<BehindIntelligence />} />
            <Route path="/impact" element={<BusinessImpact />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
