import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import AddSource from './pages/AddSource'
import BrowseWiki from './pages/BrowseWiki'
import Ask from './pages/Ask'
import './App.css'

export default function App() {
  return (
    <BrowserRouter>
      <nav>
        <NavLink to="/">Add Source</NavLink>
        <NavLink to="/wiki">Browse Wiki</NavLink>
        <NavLink to="/ask">Ask</NavLink>
      </nav>
      <main>
        <Routes>
          <Route path="/"     element={<AddSource />} />
          <Route path="/wiki" element={<BrowseWiki />} />
          <Route path="/ask"  element={<Ask />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}
