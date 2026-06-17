const STEPS = [
  "Спецификация", "ОКЭД", "Поставщики", "РПП", "Email",
  "Нормализация", "Анализ", "Шаблон", "МАЦ"
];

const STATUS_STEP = {
  draft: 0, classified: 1, suppliers_found: 2,
  rfq_sent: 3, responses_received: 5, analyzed: 7, completed: 8,
};

export default function StepProgress({ status }) {
  const current = STATUS_STEP[status] ?? 0;
  return (
    <div className="step-progress">
      {STEPS.map((s, i) => (
        <div key={i} className={`step ${i <= current ? "done" : ""} ${i === current ? "active" : ""}`}>
          <div className="step-circle">{i < current ? "✓" : i + 1}</div>
          <div className="step-label">{s}</div>
          {i < STEPS.length - 1 && <div className="step-line" />}
        </div>
      ))}
    </div>
  );
}
