import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import NewProcurement from "./pages/NewProcurement";
import Suppliers from "./pages/Suppliers";
import Analysis from "./pages/Analysis";
import Report from "./pages/Report";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/new" element={<NewProcurement />} />
        <Route path="/procurement/:id/suppliers" element={<Suppliers />} />
        <Route path="/procurement/:id/analysis" element={<Analysis />} />
        <Route path="/procurement/:id/report" element={<Report />} />
      </Routes>
    </Layout>
  );
}
