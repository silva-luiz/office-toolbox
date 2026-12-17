import { BrowserRouter, Link, NavLink, Route, Routes } from 'react-router'

import { LogoMark } from './components/Logo'
import { AdminPage } from './pages/AdminPage'
import { HomePage } from './pages/HomePage'
import { ToolRoute } from './pages/ToolRoute'

const REPOSITORY_URL = 'https://github.com/silva-luiz/office-toolbox'

export default function App() {
  return (
    <BrowserRouter>
      <div className="layout">
        <header className="site-header">
          <div className="container site-header__inner">
            <Link to="/" className="brand">
              <LogoMark />
              <span>Office Toolbox</span>
            </Link>
            <nav className="site-nav" aria-label="Principal">
              <NavLink to="/" end>
                Ferramentas
              </NavLink>
              <NavLink to="/admin">Administração</NavLink>
            </nav>
          </div>
        </header>

        <main className="container site-main">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/ferramentas/:slug" element={<ToolRoute />} />
            <Route path="/admin" element={<AdminPage />} />
          </Routes>
        </main>

        <footer className="site-footer">
          <div className="container site-footer__inner">
            <span className="brand brand--small">
              <LogoMark size={20} />
              <span>Office Toolbox</span>
            </span>
            <p>
              Software livre. Os arquivos e dados que você usa aqui ficam no servidor da sua
              empresa.
            </p>
            <a href={REPOSITORY_URL} target="_blank" rel="noreferrer">
              Código-fonte no GitHub
            </a>
          </div>
        </footer>
      </div>
    </BrowserRouter>
  )
}
