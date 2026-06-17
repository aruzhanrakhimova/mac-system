import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getProcurementSuppliers, getProcurement, submitSupplierResponse, getSupplierResponse } from "../api";
import StepProgress from "../components/StepProgress";

export default function Suppliers() {
  const { id } = useParams();
  const nav = useNavigate();
  const [proc, setProc] = useState(null);
  const [suppliers, setSuppliers] = useState([]);
  const [responses, setResponses] = useState({});
  const [forms, setForms] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getProcurement(id).then(r => setProc(r.data));
    getProcurementSuppliers(id).then(r => {
      setSuppliers(r.data);
      r.data.forEach(s => {
        getSupplierResponse(s.id).then(rr => {
          if (rr.data) setResponses(prev => ({ ...prev, [s.id]: rr.data }));
        }).catch(() => {});
      });
    });
  }, [id]);

  const handleFormChange = (supplierId, field, value) => {
    setForms(prev => ({ ...prev, [supplierId]: { ...prev[supplierId], [field]: value } }));
  };

  const handleSubmit = async (supplier) => {
    const form = forms[supplier.id] || {};
    if (!form.unit_price) { alert("Укажите цену за единицу"); return; }
    setLoading(true);
    try {
      const r = await submitSupplierResponse(supplier.id, {
        unit_price: parseFloat(form.unit_price),
        delivery_cost: parseFloat(form.delivery_cost || 0),
        delivery_days: parseInt(form.delivery_days || 30),
        warranty_years: parseFloat(form.warranty_years || 1),
        support_24_7: form.support_24_7 === "true",
        payment_terms: form.payment_terms || "",
      });
      setResponses(prev => ({ ...prev, [supplier.id]: r.data }));
    } catch (e) { alert("Ошибка сохранения"); }
    setLoading(false);
  };

  const responseCount = Object.keys(responses).length;
  const canAnalyze = responseCount >= 2;

  return (
    <div className="page">
      <h1>Поставщики и ответы</h1>
      {proc && <StepProgress status={proc.status} />}

      <div className="page-meta">
        <span>Закупка: <strong>{proc?.object_name}</strong></span>
        <span>Ответов: <strong>{responseCount} / {suppliers.length}</strong></span>
        {canAnalyze && (
          <button className="btn btn-primary" onClick={() => nav(`/procurement/${id}/analysis`)}>
            📈 Запустить анализ →
          </button>
        )}
      </div>

      {suppliers.map(s => (
        <div key={s.id} className="card supplier-card">
          <div className="supplier-header">
            <div>
              <h3>{s.name}</h3>
              <span className="text-muted">{s.city} · {s.phone} · {s.email}</span>
            </div>
            <div className="supplier-rating">⭐ {s.rating}</div>
          </div>

          {responses[s.id] ? (
            <div className="response-summary">
              <span className="badge badge-green">✓ Ответ получен</span>
              <div className="response-grid">
                <div><strong>Цена за ед.:</strong> {responses[s.id].unit_price?.toLocaleString("ru")} тг</div>
                <div><strong>Итого:</strong> {responses[s.id].total?.toLocaleString("ru")} тг</div>
                <div><strong>Срок:</strong> {responses[s.id].delivery_days} дн.</div>
                <div><strong>Гарантия:</strong> {responses[s.id].warranty_years} лет</div>
              </div>
            </div>
          ) : (
            <div className="response-form">
              <h4>Ввести коммерческое предложение</h4>
              <div className="form-grid">
                <div className="form-group">
                  <label>Цена за единицу (тг) *</label>
                  <input type="number" placeholder="4850000"
                    onChange={e => handleFormChange(s.id, "unit_price", e.target.value)} />
                </div>
                <div className="form-group">
                  <label>Стоимость доставки (тг)</label>
                  <input type="number" placeholder="150000"
                    onChange={e => handleFormChange(s.id, "delivery_cost", e.target.value)} />
                </div>
                <div className="form-group">
                  <label>Срок поставки (дней)</label>
                  <input type="number" placeholder="30"
                    onChange={e => handleFormChange(s.id, "delivery_days", e.target.value)} />
                </div>
                <div className="form-group">
                  <label>Гарантия (лет)</label>
                  <input type="number" step="0.5" placeholder="1"
                    onChange={e => handleFormChange(s.id, "warranty_years", e.target.value)} />
                </div>
                <div className="form-group">
                  <label>Поддержка 24/7</label>
                  <select onChange={e => handleFormChange(s.id, "support_24_7", e.target.value)}>
                    <option value="false">Нет</option>
                    <option value="true">Да</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Условия оплаты</label>
                  <input type="text" placeholder="30-30-40%"
                    onChange={e => handleFormChange(s.id, "payment_terms", e.target.value)} />
                </div>
              </div>
              <button className="btn btn-primary" onClick={() => handleSubmit(s)} disabled={loading}>
                💾 Сохранить ответ
              </button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
