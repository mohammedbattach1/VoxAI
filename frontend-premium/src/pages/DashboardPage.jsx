/**
 * DashboardPage — Vue d'ensemble avec KPIs, graphiques et aperçu des avis.
 *
 * Affiche les indicateurs clés de performance, la répartition des sentiments,
 * les sources, l'évolution temporelle, le rapport qualitatif et un aperçu
 * des derniers avis.
 *
 * @param {object}   props
 * @param {object}   props.stats     - Statistiques globales (total, sentiments, sources, average_score).
 * @param {Array}    props.timeline  - Données d'évolution temporelle [{day, avg_score, count}].
 * @param {object}   props.report    - Rapport qualitatif (themes, points_forts, points_amelioration).
 * @param {Array}    props.reviews   - Liste des avis récents.
 * @param {boolean}  props.loading   - Indicateur de chargement en cours.
 * @param {Function} props.fetchAll  - Fonction de rafraîchissement des données.
 * @param {Function} props.onAdd     - Callback pour ouvrir la modale d'ajout d'avis.
 * @param {Function} props.onCsv     - Callback pour ouvrir la modale d'import CSV.
 * @param {Function} props.goToReviews - Callback pour naviguer vers la page Avis.
 */

import React from 'react';
import { RefreshCw, Upload, Plus } from 'lucide-react';

import KpiCard from '../components/KpiCard';
import SentimentChart from '../components/SentimentChart';
import TimelineChart from '../components/TimelineChart';
import ReviewCard from '../components/ReviewCard';
import ReportPanel from '../components/ReportPanel';

export default function DashboardPage({ stats, timeline, report, reviews, loading, fetchAll, onAdd, onCsv, goToReviews }) {
  const posRate = stats?.total
    ? ((stats.sentiments.Positif || 0) / stats.total * 100).toFixed(1)
    : '0';

  return (
    <div className="fade-in">
      <div className="page-header">
        <div>
          <h1>Tableau de Bord</h1>
          <p>Vue d'ensemble de l'analyse de sentiment en temps réel</p>
        </div>
        <div className="page-actions">
          <button className="btn btn-ghost" onClick={fetchAll}>
            <RefreshCw size={16} className={loading ? 'spin' : ''} /> Actualiser
          </button>
          <button className="btn btn-ghost" onClick={onCsv}>
            <Upload size={16} /> Importer CSV
          </button>
          <button className="btn btn-primary" onClick={onAdd}>
            <Plus size={16} /> Nouvel Avis
          </button>
        </div>
      </div>

      {/* --- KPIs --- */}
      <div className="kpi-row">
        <KpiCard icon="messages" color="blue" label="Total Avis" value={stats?.total || 0} />
        <KpiCard icon="star" color="yellow" label="Score Moyen" value={`${stats?.average_score || 0}/5`} />
        <KpiCard icon="trending" color="green" label="Taux Positif" value={`${posRate}%`} />
        <KpiCard icon="globe" color="violet" label="Sources" value={Object.keys(stats?.sources || {}).length} />
      </div>

      {/* --- Graphiques sentiments / sources --- */}
      <div className="charts-row">
        <div className="card">
          <div className="section-header"><span className="section-title">Répartition des Sentiments</span></div>
          <SentimentChart data={stats?.sentiments || {}} type="pie" />
        </div>
        <div className="card">
          <div className="section-header"><span className="section-title">Avis par Source</span></div>
          <SentimentChart data={stats?.sources || {}} type="bar" />
        </div>
      </div>

      {/* --- Timeline --- */}
      <div className="charts-row">
        <div className="card" style={{ gridColumn: '1 / -1' }}>
          <div className="section-header">
            <span className="section-title">Évolution du Sentiment</span>
            <span className="section-subtitle">Score moyen par jour</span>
          </div>
          <TimelineChart data={timeline} />
        </div>
      </div>

      {/* --- Rapport qualitatif --- */}
      {report && (
        <div className="report-row">
          <ReportPanel title="Thèmes Récurrents" data={report.themes} color="#a78bfa" />
          <div className="card">
            <div className="section-header"><span className="section-title">Synthèse Qualitative</span></div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div>
                <h4 style={{ fontSize: '0.82rem', color: 'var(--color-positive)', marginBottom: '0.5rem' }}>✦ Points Forts</h4>
                <div className="report-list">
                  {Object.entries(report.points_forts || {}).map(([k, v]) => (
                    <div className="report-item" key={k}>
                      <span>{k}</span>
                      <span style={{ color: 'var(--color-positive)', fontWeight: 600 }}>{v}</span>
                    </div>
                  ))}
                  {Object.keys(report.points_forts || {}).length === 0 && (
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Aucune donnée</span>
                  )}
                </div>
              </div>
              <div>
                <h4 style={{ fontSize: '0.82rem', color: 'var(--color-negative)', marginBottom: '0.5rem' }}>⚑ Points d'Amélioration</h4>
                <div className="report-list">
                  {Object.entries(report.points_amelioration || {}).map(([k, v]) => (
                    <div className="report-item" key={k}>
                      <span>{k}</span>
                      <span style={{ color: 'var(--color-negative)', fontWeight: 600 }}>{v}</span>
                    </div>
                  ))}
                  {Object.keys(report.points_amelioration || {}).length === 0 && (
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Aucune donnée</span>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* --- Aperçu des avis récents --- */}
      <div className="section-header" style={{ marginTop: '1rem' }}>
        <span className="section-title">Avis Récents</span>
        <button className="btn btn-ghost" style={{ fontSize: '0.8rem', padding: '0.4rem 0.8rem' }} onClick={goToReviews}>
          Voir tout →
        </button>
      </div>
      <div className="reviews-grid">
        {reviews.slice(0, 6).map(r => <ReviewCard key={r.id} review={r} />)}
      </div>
    </div>
  );
}
