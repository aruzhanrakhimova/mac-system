import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { analyzeReport, getProcurement } from "../api";

export default function Analysis() {
  const { id } = useParams();
  const nav = useNavigate();
  const [proc, setProc] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getProcurement(id).then(r => setProc(r.data));
    analyzeReport(id)
      .then(r => { setAnalysis(r.data); setLoading(false); })
      .catch(e => {
        setError(e.response?.data?.detail || "Ошибка анализа. Нужно минимум 2 ответа от поставщиков.");
        setLoading(false);
      });
  }, [id]);

  if (loading) return <div className="page"><div className="spinner-big" /><p>Анализируем предложения...</p></div>;
  if (error) return <div className="page"><div className="alert alert-error">{error}</div><button className="btn" onClick={() => nav(-1)}>← Назад</button></div>;

  const comparison = analysis?.comparison || [];
  const chartData = comparison.map(r => ({ name: r.supplier_name.replace("ТОО «", "").replace("»", ""), total: r.total }));
  const minTotal = Math.min(...comparison.map(r => r.total));

  return (
    <div className="page">
      <h1>Анализ цен</h1>
      {proc && <p className="text-muted">Закупка: <strong>{proc.object_name}</strong></p>}

      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-num">{analysis?.min_price?.toLocaleString("ru")} тг</div>
          <div className="stat-label">Лучшая цена</div>
        </div>
        <div className="stat-card">
          <div className="stat-num">{analysis?.avg_price?.toLocaleString("ru")} тг</div>
          <div className="stat-label">Средняя цена</div>
        </div>
        <div className="stat-card">
          <div className="stat-num" style={{color:"#10b981"}}>{analysis?.savings_absolute?.toLocaleString("ru")} тг</div>
          <div className="stat-label">Экономия ({analysis?.savings_percent?.toFixed(1)}%)</div>
        </div>
        <div className="stat-card">
          <div className="stat-num">{analysis?.suppliers_count}</div>
          <div className="stat-label">Поставщиков</div>
        </div>
      </div>

      <div className="card">
        <h2>График сравнения цен</h2>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis tickFormatter={v => `${(v/1000000).toFixed(1)}M`} />
            <Tooltip formatter={v => [`${v.toLocaleString("ru")} тг`, "Итого"]} />
            <Bar dataKey="total" radius={[4,4,0,0]}>
              {chartData.map((entry, i) => (
                <Cell key={i} fill={i === 0 ? "#10b981" : i === 1 ? "#3b82f6" : "#f59e0b"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Сравнительная таблица</h2>
        <div style={{overflowX:"auto"}}>
          <table className="table">
            <thead>
              <tr>
                <th>Место</th><th>Поставщик</th><th>Цена/ед. (тг)</th><th>Кол-во</th>
                <th>Сумма (тг)</th><th>Доставка (тг)</th><th>НДС (тг)</th>
                <th>Итого (тг)</th><th>+/- к лучшей</th><th>Score</th>
              </tr>
            </thead>
            <tbody>
              {comparison.map(r => (
                <tr key={r.supplier_id} style={{background: r.total === minTotal ? "#d1fae5" : ""}}>
                  <td style={{textAlign:"center"}}>{r.rank === 1 ? "🥇" : r.rank === 2 ? "🥈" : "🥉"}</td>
                  <td><strong>{r.supplier_name}</strong></td>
                  <td>{r.unit_price?.toLocaleString("ru")}</td>
                  <td>{r.quantity}</td>
                  <td>{r.subtotal?.toLocaleString("ru")}</td>
                  <td>{r.delivery_cost?.toLocaleString("ru")}</td>
                  <td>{r.vat_amount?.toLocaleString("ru")}</td>
                  <td><strong>{r.total?.toLocaleString("ru")}</strong></td>
                  <td style={{color: r.price_difference > 0 ? "#ef4444" : "#10b981"}}>
                    {r.price_difference > 0 ? "+" : ""}{r.price_difference?.toLocaleString("ru")} ({r.price_difference_percent?.toFixed(1)}%)
                  </td>
                  <td>{r.combined_score?.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div style={{textAlign:"right"}}>
        <button className="btn btn-primary btn-lg" onClick={() => nav(`/procurement/${id}/report`)}>
          📄 Сформировать МАЦ →
        </button>
      </div>
    </div>
  );
}
