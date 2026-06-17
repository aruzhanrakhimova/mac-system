import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getProcurements } from "../api";

const STATUS_LABELS = {
  draft: { label: "Черновик", cls: "badge-gray" },
  classified: { label: "Классифицирован", cls: "badge-blue" },
  suppliers_found: { label: "Поставщики найдены", cls: "badge-blue" },
  rfq_sent: { label: "РПП отправлен", cls: "badge-yellow" },
  responses_received: { label: "Ответы получены", cls: "badge-yellow" },
  analyzed: { label: "Анализ готов", cls: "badge-green" },
  completed: { label: "Завершён", cls: "badge-green" },
};

export default function Dashboard() {
  const [procurements, setProcurements] = useState([]);
  const nav = useNavigate();

  useEffect(() => {
    getProcurements().then(r => setProcurements(r.data)).catch(() => {});
  }, []);

  const stats = {
    total: procurements.length,
    inProgress: procurements.filter(p => !["completed", "draft"].includes(p.status)).length,
    completed: procurements.filter(p => p.status === "completed").length,
  };

  const goTo = (p) => {
    if (p.status === "analyzed" || p.status === "completed") nav(`/procurement/${p.id}/report`);
    else if (p.status === "responses_received") nav(`/procurement/${p.id}/analysis`);
    else if (["rfq_sent", "suppliers_found"].includes(p.status)) nav(`/procurement/${p.id}/suppliers`);
    else nav(`/new`);
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>Маркетинговый Анализ Цен</h1>
        <button className="btn btn-primary" onClick={() => nav("/new")}>➕ Новая закупка</button>
      </div>

      <div className="stats-row">
        <div className="stat-card"><div className="stat-num">{stats.total}</div><div className="stat-label">Всего закупок</div></div>
        <div className="stat-card"><div className="stat-num">{stats.inProgress}</div><div className="stat-label">В процессе</div></div>
        <div className="stat-card"><div className="stat-num">{stats.completed}</div><div className="stat-label">Завершено</div></div>
      </div>

      <div className="card">
        <h2>Закупки</h2>
        {procurements.length === 0 ? (
          <div className="empty-state">
            <p>Нет закупок. <button className="btn-link" onClick={() => nav("/new")}>Создать первую</button></p>
          </div>
        ) : (
          <table className="table">
            <thead><tr><th>#</th><th>Наименование</th><th>Кол-во</th><th>ОКЭД</th><th>Статус</th><th>Дата</th><th></th></tr></thead>
            <tbody>
              {procurements.map(p => {
                const s = STATUS_LABELS[p.status] || { label: p.status, cls: "badge-gray" };
                return (
                  <tr key={p.id}>
                    <td>{p.purchase_id || p.id}</td>
                    <td>{p.object_name || p.title}</td>
                    <td>{p.quantity} {p.unit}</td>
                    <td>{p.okved_code || "—"}</td>
                    <td><span className={`badge ${s.cls}`}>{s.label}</span></td>
                    <td>{new Date(p.created_at).toLocaleDateString("ru-RU")}</td>
                    <td><button className="btn btn-sm" onClick={() => goTo(p)}>Открыть →</button></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
