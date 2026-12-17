<?php

declare(strict_types=1);

namespace DevisPro\Devis;

final class ExportCsv
{
    /**
     * Exporte les devis pour le logiciel de comptabilité (encodage ISO-8859-1 attendu).
     *
     * @param list<array<string, mixed>> $devis
     */
    public function exporter(array $devis): string
    {
        $csv = "id;client;total_ht;tva;total_ttc\n";
        foreach ($devis as $d) {
            $ht = 0.0;
            foreach ($d['lignes'] as $l) {
                $ht += $l['quantite'] * $l['prix'];
            }
            $tva = round($ht * 0.18, 2);
            $csv .= sprintf("%d;%s;%.2f;%.2f;%.2f\n", $d['id'], $d['client'], $ht, $tva, $ht + $tva);
        }

        return utf8_decode($csv);
    }
}
