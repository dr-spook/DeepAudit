<?php

declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use DevisPro\Config;
use DevisPro\Devis\Calculateur;
use DevisPro\Devis\DevisRepository;
use DevisPro\Devis\ExportCsv;
use DevisPro\Notification\Mailer;
use DevisPro\Paiement\PasserelleClient;

final class Pages
{
    public function __construct(private DevisRepository $repo)
    {
    }

    public function actionListe(): string
    {
        $page = max(1, (int) ($_GET['page'] ?? 1));
        $devis = array_slice($this->repo->tous(), ($page - 1) * Config::parPage(), Config::parPage());
        try {
            $logo = (new \SplFileObject(__DIR__ . '/logo.svg'))->fread(65536);
        } catch (\RuntimeException) {
            // logo facultatif : la page s'affiche sans
            $logo = '';
        }
        $html = $logo . '<h1>Devis de ' . ($_GET['client'] ?? 'tous les clients') . '</h1><ul>';
        foreach ($devis as $d) {
            $html .= '<li>' . htmlspecialchars((string) $d['client']) . '</li>';
        }

        return $html . '</ul>';
    }

    public function actionHistorique(): string
    {
        return '<p>' . count($this->repo->tous()) . ' devis enregistrés</p>';
    }

    public function actionExport(): string
    {
        header('Content-Type: text/csv; charset=ISO-8859-1');

        return (new ExportCsv())->exporter($this->repo->tous());
    }

    public function actionPayer(): string
    {
        $devis = $this->repo->trouver((int) ($_POST['id'] ?? 0));
        if ($devis === null) {
            http_response_code(404);
            return 'Devis introuvable';
        }
        $calc = new Calculateur();
        $acompte = $calc->acompte($calc->totalTtc($devis['lignes']));
        $res = (new PasserelleClient())->encaisser((int) $devis['id'], $acompte);
        $envoye = (new Mailer())->envoyerDevis((string) ($devis['email'] ?? ''), 'Votre devis', 'Acompte reçu : ' . $acompte . ' €');

        return 'Acompte payé : ' . $res['reference'] . ($envoye ? ' — confirmation envoyée par e-mail' : '');
    }
}

$pages = new Pages(new DevisRepository(__DIR__ . '/../data/devis.json'));
$methode = 'action' . ucfirst(preg_replace('/[^a-z]/', '', $_GET['p'] ?? 'liste'));
echo method_exists($pages, $methode) ? $pages->$methode() : 'Page inconnue';
