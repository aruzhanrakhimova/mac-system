import { NavLink } from "react-router-dom";

export default function Layout({ children }) {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <span className="logo-icon">📊</span>
          <div>
            <div className="logo-title">МАЦ</div>
            <div className="logo-sub">Анализ цен</div>
          </div>
        </div>
        <nav className="sidebar-nav">
          <NavLink to="/" end className={({isActive}) => isActive ? "nav-link active" : "nav-link"}>
            🏠 Главная
          </NavLink>
          <NavLink to="/new" className={({isActive}) => isActive ? "nav-link active" : "nav-link"}>
            ➕ Новая закупка
          </NavLink>
        </nav>
        <div className="sidebar-footer">
          <span>Версия 1.0.0</span>
        </div>
      </aside>
      <main className="main-content">{children}</main>
    </div>
  );
}
