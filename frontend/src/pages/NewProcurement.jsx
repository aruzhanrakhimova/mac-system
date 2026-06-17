import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { uploadSpecification, classifyOkved, findSuppliers, updateStatus } from "../api";
import StepProgress from "../components/StepProgress";

export default function NewProcurement() {
  const [step, setStep] = useState(0);
  const [proc, setProc] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef();
  const nav = useNavigate();

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setLoading(true); setError("");
    try {
      const fd = new FormData();
      fd.append("file", file);
      const r = await uploadSpecification(fd);
      setProc(r.data);
      setStep(1);
    } catch { setError("Ошибка загрузки файла"); }
    setLoading(false);
  };

  const handleClassify = async () => {
    setLoading(true); setError("");
    try {
      const r = await classifyOkved(proc.id);
      setProc(r.data); setStep(2);
    } catch { setError("Ошибка классификации"); }
    setLoading(false);
  };

  const handleFindSuppliers = async () => {
    setLoading(true); setError("");
    try {
      await findSuppliers(proc.id);
      setStep(3);
    } catch { setError("Ошибка поиска поставщиков"); }
    setLoading(false);
  };

  const handleSendRFQ = async () => {
    setLoading(true);
    try {
      await updateStatus(proc.id, "rfq_sent");
      nav(`/procurement/${proc.id}/suppliers`);
    } catch { setError("Ошибка"); }
    setLoading(false);
  };

  return (
    <div className="page">
      <h1>Новая закупка</h1>
      {proc && <StepProgress status={proc.status} />}

      {error && <div className="alert alert-error">{error}</div>}

      {step === 0 && (
        <div className="card">
          <h2>Шаг 1: Загрузить техническую спецификацию</h2>
          <p className="text-muted">Загрузите файл Word (.docx) с технической спецификацией закупки.</p>
          <div
            className="dropzone"
            onClick={() => fileRef.current.click()}
            onDragOver={e => e.preventDefault()}
            onDrop={e => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f) { const dt = new DataTransfer(); dt.items.add(f); fileRef.current.files = dt.files; handleUpload({target: {files: [f]}}); }}}
          >
            {loading ? <div className="spinner" /> : <>
              <div className="dropzone-icon">📄</div>
              <div>Перетащите .docx файл или нажмите для выбора</div>
              <div className="text-muted" style={{fontSize:"0.85rem"}}>Поддерживаются форматы Word (.docx)</div>
            </>}
          </div>
          <input ref={fileRef} type="file" accept=".docx" style={{display:"none"}} onChange={handleUpload} />
        </div>
      )}

      {step >= 1 && proc && (
        <div className="card">
          <h2>Спецификация загружена ✓</h2>
          <div className="info-grid">
            <div><strong>Наименование:</strong> {proc.object_name}</div>
            <div><strong>Количество:</strong> {proc.quantity} {proc.unit}</div>
            <div><strong>Место поставки:</strong> {proc.delivery_location}</div>
            <div><strong>Условия оплаты:</strong> {proc.payment_terms}</div>
          </div>
          {Object.keys(proc.technical_requirements || {}).length > 0 && (
            <details style={{marginTop:"1rem"}}>
              <summary><strong>Технические требования</strong></summary>
              <div className="tech-reqs">
                {Object.entries(proc.technical_requirements).slice(0, 10).map(([k, v]) => (
                  <div key={k}><strong>{k}:</strong> {v}</div>
                ))}
              </div>
            </details>
          )}
          {step === 1 && (
            <button className="btn btn-primary" onClick={handleClassify} disabled={loading}>
              {loading ? "Классификация..." : "🔍 Определить ОКЭД →"}
            </button>
          )}
        </div>
      )}

      {step >= 2 && proc && (
        <div className="card">
          <h2>Классификация ОКЭД ✓</h2>
          <div className="info-grid">
            <div><strong>Код ОКЭД:</strong> <span className="badge badge-blue">{proc.okved_code}</span></div>
            <div><strong>Категория:</strong> {proc.okved_name}</div>
          </div>
          {step === 2 && (
            <button className="btn btn-primary" onClick={handleFindSuppliers} disabled={loading}>
              {loading ? "Поиск..." : "🏢 Найти поставщиков →"}
            </button>
          )}
        </div>
      )}

      {step >= 3 && (
        <div className="card">
          <h2>Поставщики найдены ✓</h2>
          <p>Система нашла релевантных поставщиков по категории ОКЭД.</p>
          <button className="btn btn-primary" onClick={handleSendRFQ} disabled={loading}>
            {loading ? "..." : "📧 Отправить РПП поставщикам →"}
          </button>
        </div>
      )}
    </div>
  );
}
