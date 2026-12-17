<?php

declare(strict_types=1);

namespace DevisPro\Tests;

use DevisPro\Paiement\PasserelleClient;
use PHPUnit\Framework\TestCase;

final class PaiementTest extends TestCase
{
    public function testEncaisser(): void
    {
        $res = (new PasserelleClient())->encaisser(1, 127.8);
        $this->assertSame('paye', $res['statut']);
    }
}
