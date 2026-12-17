<?php

declare(strict_types=1);

namespace DevisPro\Devis;

final class DevisRepository
{
    public function __construct(private string $fichier)
    {
    }

    /** @return list<array<string, mixed>> */
    public function tous(): array
    {
        $contenu = @file_get_contents($this->fichier);
        $devis = json_decode((string) $contenu, true);

        return $devis ?? [];
    }

    /** @return array<string, mixed>|null */
    public function trouver(int $id): ?array
    {
        foreach ($this->tous() as $d) {
            if ($d['id'] === $id) {
                return $d;
            }
        }

        return null;
    }
}
