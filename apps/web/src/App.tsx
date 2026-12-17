import { BrowserRouter, Link, Route, Routes } from 'react-router'

import { HomePage } from './pages/HomePage'
import { ToolRoute } from './pages/ToolRoute'

export default function App() {
  return (
    <BrowserRouter>
      <header className="site-header">
        <Link to="/" className="brand">
          Office Toolbox
        </Link>
      </header>
      <main className="site-main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/ferramentas/:slug" element={<ToolRoute />} />
        </Routes>
      </main>
      <footer className="site-footer">Código aberto · seus arquivos não saem da sua empresa</footer>
    </BrowserRouter>
  )
}
