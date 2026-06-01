/**
 * ReportPage — Rapport d'analyse synthétique généré par l'agent IA.
 *
 * Présente une vue structurée en 4 sections :
 *  1. Répartition des sentiments (camembert + barres)
 *  2. Évolution temporelle du sentiment
 *  3. Thèmes récurrents
 *  4. Points forts et points d'amélioration
 *
 * @param {object} props
 * @param {object} props.stats    - Statistiques globales (total, sentiments).
 * @param {Array}  props.timeline - Données d'évolution temporelle.
 * @param {object} props.report   - Rapport qualitatif (themes, points_forts, points_amelioration).
 */

import React from 'react';

import SentimentChart from '../components/SentimentChart';
import TimelineChart from '../components/TimelineChart';
import ReportPanel from '../components/ReportPanel';

export default function ReportPage({ stats, timeline, report }) {
  const total = stats?.total || 0;

  return (
    <div className="fade-in">
      <div className="page-header">
        <div>
          <h1>Rapport d'Analyse</h1>
          <p>Synthèse automatique générée par l'agent IA — {total} avis analysés</p>
        </div>
      </div>

      {/* --- Section 1 : Répartition des sentiments --- */}
      <div className="card" style={{ marginBottom: '1.75rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>1. Répartition des Sentiments</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', alignItems: 'center' }}>
          <SentimentChart data={stats?.sentiments || {}} type="pie" />
          <div className="report-list">
            {Object.entries(stats?.sentiments || {}).map(([k, v]) => (
              <div className="report-item" key={k}>
                <span className={`badge badge-${k.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')}`}>{k}</span>
                <div className="report-bar">
                  <div
                    className="report-bar-fill"
                    style={{
                      width: `${(v / total * 100)}%`,
                      background: k === 'Positif' ? 'var(--color-positive)' : k === 'Négatif' ? 'var(--color-negative)' : 'var(--color-neutral)',
                    }}
                  />
                </div>
                <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>{v} ({(v / total * 100).toFixed(0)}%)</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* --- Section 2 : Timeline --- */}
      <div className="card" style={{ marginBottom: '1.75rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>2. Évolution du Sentiment dans le Temps</h3>
        <TimelineChart data={timeline} />
      </div>

      {/* --- Sections 3 & 4 : Thèmes + Tendances --- */}
      <div className="report-row">
        <ReportPanel title="3. Thèmes Récurrents" data={report?.themes || {}} color="#a78bfa" />
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>4. Tendances Principales</h3>
          <div style={{ marginBottom: '1.25rem' }}>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--color-positive)', marginBottom: '0.5rem' }}>✦ Points Forts du Produit / Service</h4>
            <div className="report-list">
              {Object.entries(report?.points_forts || {}).map(([k, v]) => (
                <div className="report-item" key={k}>
                  <span>{k}</span>
                  <span style={{ color: 'var(--color-positive)', fontWeight: 600 }}>{v} mentions</span>
                </div>
              ))}
              {Object.keys(report?.points_forts || {}).length === 0 && (
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Pas assez de données positives</span>
              )}
            </div>
          </div>
          <div>
            <h4 style={{ fontSize: '0.85rem', color: 'var(--color-negative)', marginBottom: '0.5rem' }}>⚑ Points d'Amélioration Mentionnés</h4>
            <div className="report-list">
              {Object.entries(report?.points_amelioration || {}).map(([k, v]) => (
                <div className="report-item" key={k}>
                  <span>{k}</span>
                  <span style={{ color: 'var(--color-negative)', fontWeight: 600 }}>{v} mentions</span>
                </div>
              ))}
              {Object.keys(report?.points_amelioration || {}).length === 0 && (
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Pas assez de données négatives</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
