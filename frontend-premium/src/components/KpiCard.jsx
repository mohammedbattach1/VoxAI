/**
 * KpiCard — Carte d'indicateur clé de performance.
 *
 * Affiche une icône colorée, un label descriptif et une valeur numérique.
 * Les icônes sont résolues dynamiquement depuis un mapping prédéfini.
 *
 * @param {object}        props
 * @param {string}        props.icon  - Clé de l'icône ("messages", "star", "trending", "globe").
 * @param {string}        props.color - Classe CSS de couleur ("blue", "yellow", "green", "violet").
 * @param {string}        props.label - Libellé de l'indicateur.
 * @param {string|number} props.value - Valeur affichée.
 */

import React from 'react';
import { MessageCircle, Star, TrendingUp, Globe } from 'lucide-react';

const ICONS = {
  messages: MessageCircle,
  star: Star,
  trending: TrendingUp,
  globe: Globe,
};

export default function KpiCard({ icon, color, label, value }) {
  const Icon = ICONS[icon] || MessageCircle;
  return (
    <div className="card kpi">
      <div className={`kpi-icon ${color}`}><Icon size={22} /></div>
      <div>
        <div className="kpi-label">{label}</div>
        <div className="kpi-value">{value}</div>
      </div>
    </div>
  );
}
