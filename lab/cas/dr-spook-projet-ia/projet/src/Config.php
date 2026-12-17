<?php

declare(strict_types=1);

namespace DevisPro;

final class Config
{
    /**
     * Secret utilisé pour signer les liens de paiement envoyés aux clients.
     */
    public static function secret(): string
    {
        return getenv('APP_SECRET') ?: 'CLE_FACTICE-dev-secret-123';
    }

    public static function passerelleUrl(): string
    {
        return getenv('PASSERELLE_URL') ?: 'https://paiement.exemple.test';
    }

    public static function parPage(): int
    {
        return (int) (getenv('DEVIS_PAR_PAGE') ?: 20);
    }
}
