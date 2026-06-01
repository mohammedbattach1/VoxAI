/**
 * ReviewCard — Carte d'affichage d'un avis client analysé.
 *
 * Présente le texte de l'avis avec son badge de sentiment, la date,
 * la source, le score en étoiles, les thèmes détectés et les mots-clés.
 *
 * @param {object} props
 * @param {object} props.review - Objet avis avec text, sentiment, score, date, source, themes, keywords.
 */

import React from 'react';
import { Star } from 'lucide-react';

export default function ReviewCard({ review }) {
  const badgeClass = review.sentiment === 'Positif'
    ? 'badge-positif'
    : review.sentiment === 'Négatif'
      ? 'badge-negatif'
      : 'badge-neutre';

  const keywords = (review.keywords || '').split(',').map(k => k.trim()).filter(Boolean);
  const themes = (review.themes || '').split(',').map(t => t.trim()).filter(Boolean);

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
          <span className={`badge ${badgeClass}`}>{review.sentiment}</span>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            {new Date(review.date).toLocaleDateString('fr-FR')}
          </span>
        </div>
        <p className="review-text">"{review.text}"</p>
      </div>
      <div className="review-meta">
        <div className="review-meta-row">
          <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            {review.source}
          </span>
          <div className="stars">
            {Array.from({ length: 5 }).map((_, i) => (
              <Star key={i} size={13} fill={i < review.score ? '#fbbf24' : 'transparent'} color={i < review.score ? '#fbbf24' : 'var(--border-subtle)'} />
            ))}
          </div>
        </div>
        {themes.length > 0 && (
          <div className="review-tags">
            {themes.map((t, i) => <span key={i} className="tag tag-theme">{t}</span>)}
          </div>
        )}
        {keywords.length > 0 && (
          <div className="review-tags">
            {keywords.map((k, i) => <span key={i} className="tag">{k}</span>)}
          </div>
        )}
      </div>
    </div>
  );
}
