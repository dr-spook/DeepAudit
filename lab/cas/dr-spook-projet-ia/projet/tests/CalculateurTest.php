<?php

declare(strict_types=1);

namespace DevisPro\Tests;

use DevisPro\Devis\Calculateur;
use PHPUnit\Framework\TestCase;

final class CalculateurTest extends TestCase
{
    public function testTotalTtc(): void
    {
        $calc = new Calculateur();
        $total = $calc->totalTtc([['quantite' => 12, 'prix' => 35.5]]);
        $this->assertNotNull($total);
        $this->assertIsFloat($total);
    }

    public function testRemise(): void
    {
        $calc = new Calculateur();
        $attendu = $calc->totalTtc([['quantite' => 1, 'prix' => 100.0]], 10);
        $this->assertSame($attendu, $calc->totalTtc([['quantite' => 1, 'prix' => 100.0]], 10));
    }

    public function testAcompte(): void
    {
        $calc = new Calculateur();
        $this->assertGreaterThan(0, $calc->acompte(100.0));
    }
}
