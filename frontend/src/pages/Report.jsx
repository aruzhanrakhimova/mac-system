import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getReport, getProcurement, getProcurementSuppliers, downloadReport } from "../api";

export default function Report() {
  const { id } = useParams();
  const [proc, setProc] = useState(null);
  const [report, setReport] = useState(null);
  const [suppliers, setSuppliers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getProcurement(id), getReport(id), getProcurementSuppliers(id)])
      .then(([p, r, s]) => { setProc(p.data); setReport(r.data); setSuppliers(s.data); })
      .finally(() => setLoading(false));
  }, [id]);

  const handleDownload = async () => {
    const r = await downloadReport(id);
    const url = URL.createObjectURL(new Blob([r.data]));
    const a = document.createElement("a");
    a.href = url; a.download = `MAC_${id}.xlsx`; a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) return <div className="page"><div className="spinner-big" /></div>;
  if (!report) return <div className="page"><div className="alert alert-error">Отчёт не найден. Сначала запустите анализ.</div></div>;

  const data = report.report_data || {};
  const comparison = data.comparison || [];
  const best = comparison.find(r => r.rank === 1);
  const supMap = Object.fromEntries(suppliers.map(s => [s.id, s]));

  return (
    <div className="page">
      <div className="page-header">
        <h1>📄 Маркетинговый Анализ Цен</h1>
        <button className="btn btn-primary" onClick={handleDownload}>⬇ Скачать Excel</button>
      </div>

      <div className="mac-header card">
        <div className="mac-title">МАРКЕТИНГОВЫЙ АНАЛИЗ ЦЕН</div>
        <div className="mac-meta-grid">
          <div><span>Предмет закупки:</span> <strong>{proc?.object_name}</strong></div>
          <div><span>Номер закупки:</span> <strong>{proc?.purchase_id || "—"}</strong></div>
          <div><span>Место поставки:</span> <strong>{proc?.delivery_location}</strong></div>
          <div><span>ОКЭД:</span> <strong>{proc?.okved_code} — {proc?.okved_name}</strong></div>
          <div><span>Условия поставки:</span> <strong>{proc?.delivery_terms}</strong></div>
          <div><span>Условия оплаты:</span> <strong>{proc?.payment_terms}</strong></div>
        </div>
      </div>

      <div className="card">
        <h2>Таблица сравнения предложений</h2>
        <div style={{overflowX:"auto"}}>
          <table className="table mac-table">
            <thead>
              <tr>
                <th>Поставщик</th><th>Цена/ед.</th><th>Кол-во</th><th>Сумма</th>
                <th>Доставка</th><th>НДС 16%</th><th>Итого</th><th>Разница к лучшей</th>
              </tr>
            </thead>
            <tbody>
              {comparison.map(r => (
                <tr key={r.supplier_id} className={r.rank === 1 ? "best-row" : ""}>
                  <td>{r.rank === 1 && "✅ "}<strong>{r.supplier_name}</strong></td>
                  <td>{r.unit_price?.toLocaleString("ru")} тг</td>
                  <td>{r.quantity}</td>
                  <td>{r.subtotal?.toLocaleString("ru")} тг</td>
                  <td>{r.delivery_cost?.toLocaleString("ru")} тг</td>
                  <td>{r.vat_amount?.toLocaleString("ru")} тг</td>
                  <td><strong>{r.total?.toLocaleString("ru")} тг</strong></td>
                  <td>{r.price_difference === 0 ? <span className="badge badge-green">Лучшая</span> : <span className="text-danger">+{r.price_difference?.toLocaleString("ru")} тг (+{r.price_difference_percent?.toFixed(1)}%)</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h2>Анализ качественных критериев</h2>
        <table className="table">
          <thead>
            <tr><th>Критерий</th>{comparison.map(r => <th key={r.supplier_id}>{r.supplier_name.replace("ТОО «","").replace("»","")}</th>)}</tr>
          </thead>
          <tbody>
            <tr><td><strong>Срок поставки</strong></td>{comparison.map(r => <td key={r.supplier_id}>{r.delivery_days} дн.</td>)}</tr>
            <tr><td><strong>Гарантия</strong></td>{comparison.map(r => <td key={r.supplier_id}>{r.warranty_years} лет</td>)}</tr>
            <tr><td><strong>Поддержка 24/7</strong></td>{comparison.map(r => <td key={r.supplier_id}>{r.support_24_7 ? "✅ Да" : "❌ Нет"}</td>)}</tr>
            <tr><td><strong>Условия оплаты</strong></td>{comparison.map(r => <td key={r.supplier_id}>{r.payment_terms || "—"}</td>)}</tr>
            <tr><td><strong>Рейтинг</strong></td>{comparison.map(r => <td key={r.supplier_id}>⭐ {supMap[r.supplier_id]?.rating || "—"}</td>)}</tr>
          </tbody>
        </table>
      </div>

      {best && (
        <div className="card recommendation">
          <h2>✅ Рекомендация</h2>
          <div className="rec-supplier">Рекомендуемый поставщик: <strong>{best.supplier_name}</strong></div>
          <ul className="rec-reasons">
            <li>✅ <strong>Лучшая цена:</strong> {best.total?.toLocaleString("ru")} тг</li>
            <li>✅ <strong>Срок поставки:</strong> {best.delivery_days} дней</li>
            <li>✅ <strong>Гарантия:</strong> {best.warranty_years} лет</li>
            {best.support_24_7 && <li>✅ <strong>Техподдержка 24/7</strong></li>}
            <li>✅ <strong>Комбинированный Score:</strong> {best.combined_score?.toFixed(1)}/100</li>
          </ul>
          <div className="rec-savings">
            <strong>Экономия по сравнению с максимальной ценой:</strong>{" "}
            {report.savings_absolute?.toLocaleString("ru")} тг ({report.savings_percent?.toFixed(1)}%)
          </div>

          <div className="signature-block">
            <div><strong>Подготовил:</strong> _______________________</div>
            <div><strong>Согласовано:</strong> _______________________</div>
            <div><strong>Дата:</strong> {new Date().toLocaleDateString("ru-RU")}</div>
          </div>
        </div>
      )}
    </div>
  );
}
