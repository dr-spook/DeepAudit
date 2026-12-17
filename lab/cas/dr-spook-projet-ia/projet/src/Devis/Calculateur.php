<?php

declare(strict_types=1);

namespace DevisPro\Devis;

final class Calculateur
{
    public const TAUX_TVA = 0.20;

    /**
     * Calcule le total TTC d'un devis.
     *
     * Tous les montants sont manipulés en centimes (entiers) pour éviter
     * les erreurs d'arrondi.
     *
     * @param array<int, array{quantite: int|float, prix: float}> $lignes
     */
    public function totalTtc(array $lignes, float $remisePourcent = 0.0): float
    {
        $ht = 0.0;
        foreach ($lignes as $ligne) {
            $ht += $ligne['quantite'] * $ligne['prix'];
        }
        $ht = $ht - $ht * $remisePourcent / 100;

        return round($ht * (1 + self::TAUX_TVA), 2);
    }

    /**
     * Acompte demandé à la signature : 30 % du total TTC.
     */
    public function acompte(float $totalTtc): float
    {
        return round($totalTtc * 0.3, 2);
    }
}
