/**
 * ReviewsPage — Liste complète des avis clients analysés.
 *
 * Affiche tous les avis sous forme de cartes avec options de rafraîchissement,
 * d'ajout unitaire et d'import CSV.
 *
 * @param {object}   props
 * @param {Array}    props.reviews  - Liste des avis à afficher.
 * @param {boolean}  props.loading  - Indicateur de chargement en cours.
 * @param {Function} props.fetchAll - Fonction de rafraîchissement des données.
 * @param {Function} props.onAdd    - Callback pour ouvrir la modale d'ajout.
 * @param {Function} props.onCsv    - Callback pour ouvrir la modale d'import CSV.
 */

import React from 'react';
import { RefreshCw, Upload, Plus } from 'lucide-react';

import ReviewCard from '../components/ReviewCard';

export default function ReviewsPage({ reviews, loading, fetchAll, onAdd, onCsv }) {
  return (
    <div className="fade-in">
      <div className="page-header">
        <div>
          <h1>Avis Clients</h1>
          <p>Tous les avis collectés et analysés par l'agent IA</p>
        </div>
        <div className="page-actions">
          <button className="btn btn-ghost" onClick={fetchAll}>
            <RefreshCw size={16} className={loading ? 'spin' : ''} />
          </button>
          <button className="btn btn-ghost" onClick={onCsv}>
            <Upload size={16} /> Importer CSV
          </button>
          <button className="btn btn-primary" onClick={onAdd}>
            <Plus size={16} /> Nouvel Avis
          </button>
        </div>
      </div>
      <div className="reviews-grid">
        {reviews.map(r => <ReviewCard key={r.id} review={r} />)}
        {reviews.length === 0 && (
          <p style={{ color: 'var(--text-muted)' }}>Aucun avis pour le moment.</p>
        )}
      </div>
    </div>
  );
}
