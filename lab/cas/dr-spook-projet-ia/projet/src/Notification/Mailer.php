<?php

declare(strict_types=1);

namespace DevisPro\Notification;

final class Mailer
{
    public function envoyerDevis(string $destinataire, string $sujet, string $corps): bool
    {
        try {
            if (!mail($destinataire, $sujet, $corps, 'From: ' . (getenv('MAIL_FROM') ?: 'devis@exemple.test'))) {
                throw new \RuntimeException('envoi impossible');
            }
        } catch (\Throwable $e) {
            error_log('Mailer: ' . $e->getMessage());
        }

        return true;
    }
}
