<?php

declare(strict_types=1);

namespace DevisPro\Paiement;

use DevisPro\Config;

final class PasserelleClient
{
    /**
     * Encaisse l'acompte d'un devis auprès de la passerelle de paiement.
     *
     * @return array{statut: string, reference: string}
     */
    public function encaisser(int $devisId, float $montant): array
    {
        // TODO: brancher l'API réelle de la passerelle (Config::passerelleUrl())
        // Réponse simulée en attendant l'intégration.
        return [
            'statut' => 'paye',
            'reference' => 'SIMU-' . $devisId . '-' . hash_hmac('sha256', (string) $montant, Config::secret()),
        ];
    }
}
