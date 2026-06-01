/**
 * App — Composant racine de l'application VoxAI.
 *
 * Gère le routage par état entre les 3 pages principales (Dashboard,
 * Avis Clients, Rapport), le filtre produit global, et les modales
 * d'ajout/import.
 *
 * L'URL de l'API est chargée depuis la variable d'environnement
 * VITE_API_URL définie dans le fichier .env.
 */

import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import {
  MessageSquare, LayoutDashboard, FileText, Upload, Plus, RefreshCw,
  Loader2,
} from 'lucide-react';

import DashboardPage from './pages/DashboardPage';
import ReviewsPage from './pages/ReviewsPage';
import ReportPage from './pages/ReportPage';
import AddReviewModal from './components/AddReviewModal';
import ImportCsvModal from './components/ImportCsvModal';

/** URL de l'API backend, chargée depuis les variables d'environnement Vite */
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [stats, setStats] = useState(null);
  const [timeline, setTimeline] = useState([]);
  const [report, setReport] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState('');
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showCsvModal, setShowCsvModal] = useState(false);

  /**
   * Charge toutes les données depuis l'API en parallèle.
   * Applique le filtre produit s'il est sélectionné.
   */
  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const pid = selectedProduct || undefined;
      const params = pid ? { product_id: pid } : {};
      const [s, t, rep, r, p] = await Promise.all([
        axios.get(`${API}/stats/`, { params }),
        axios.get(`${API}/stats/timeline/`, { params }),
        axios.get(`${API}/stats/report/`, { params }),
        axios.get(`${API}/reviews/`, { params: { ...params, limit: 50 } }),
        axios.get(`${API}/products/`),
      ]);
      setStats(s.data);
      setTimeline(t.data);
      setReport(rep.data);
      setReviews(r.data);
      setProducts(p.data);
    } catch (err) {
      console.error('Erreur lors du chargement des données :', err);
    } finally {
      setLoading(false);
    }
  }, [selectedProduct]);

  useEffect(() => { fetchAll(); }, [fetchAll]);

  /** Callback partagé : ferme la modale active et rafraîchit les données */
  const onAdded = () => {
    setShowAddModal(false);
    setShowCsvModal(false);
    fetchAll();
  };

  return (
    <div className="app-layout">
      {/* ===== SIDEBAR ===== */}
      <aside className="sidebar">
        <div className="sidebar-logo">
          <MessageSquare size={24} />
          <span>VoxAI</span>
        </div>

        <nav className="sidebar-nav">
          <button className={`nav-item ${page === 'dashboard' ? 'active' : ''}`} onClick={() => setPage('dashboard')}>
            <LayoutDashboard size={18} /> Dashboard
          </button>
          <button className={`nav-item ${page === 'reviews' ? 'active' : ''}`} onClick={() => setPage('reviews')}>
            <MessageSquare size={18} /> Avis Clients
          </button>
          <button className={`nav-item ${page === 'report' ? 'active' : ''}`} onClick={() => setPage('report')}>
            <FileText size={18} /> Rapport
          </button>
        </nav>

        <div className="sidebar-product-filter">
          <label>Filtrer par produit</label>
          <select
            value={selectedProduct}
            onChange={e => setSelectedProduct(e.target.value)}
            style={{ width: '100%' }}
          >
            <option value="">Tous les produits</option>
            {products.map(p => (
              <option key={p.id} value={p.id}>{p.name}</option>
            ))}
          </select>
        </div>
      </aside>

      {/* ===== MAIN ===== */}
      <main className="main-content">
        {loading && !stats ? (
          <div className="loading-center">
            <Loader2 size={40} className="spin" style={{ color: 'var(--accent-blue)' }} />
          </div>
        ) : (
          <>
            {page === 'dashboard' && (
              <DashboardPage
                stats={stats} timeline={timeline} report={report} reviews={reviews}
                loading={loading} fetchAll={fetchAll}
                onAdd={() => setShowAddModal(true)}
                onCsv={() => setShowCsvModal(true)}
                goToReviews={() => setPage('reviews')}
              />
            )}
            {page === 'reviews' && (
              <ReviewsPage
                reviews={reviews} loading={loading} fetchAll={fetchAll}
                onAdd={() => setShowAddModal(true)}
                onCsv={() => setShowCsvModal(true)}
              />
            )}
            {page === 'report' && (
              <ReportPage stats={stats} timeline={timeline} report={report} />
            )}
          </>
        )}
      </main>

      {/* ===== MODALES ===== */}
      {showAddModal && (
        <AddReviewModal
          products={products} apiUrl={API}
          onClose={() => setShowAddModal(false)} onAdded={onAdded}
        />
      )}
      {showCsvModal && (
        <ImportCsvModal
          products={products} apiUrl={API}
          onClose={() => setShowCsvModal(false)} onDone={onAdded}
        />
      )}
    </div>
  );
}
