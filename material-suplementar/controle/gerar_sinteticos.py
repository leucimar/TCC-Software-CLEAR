"""Recria os 521 casos sintéticos do controle em uma pasta nova."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath

LIMIT = 1024 * 1024


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destino', type=Path)
    args = parser.parse_args()
    with Path(__file__).with_name('manifesto.jsonl').open(encoding='utf-8') as fp:
        items = [json.loads(line) for line in fp]
    expected = {
        PureWindowsPath(r['relative']).as_posix(): r for r in items
        if r['provenance'].get('third_party_content') is False
    }
    args.destino.mkdir(parents=True, exist_ok=False)
    generated = set()

    def add(relative, payload=None, **_):
        name = relative.as_posix()
        record = expected[name]
        data = payload if payload is not None else b''
        if len(data) != record['bytes'] or hashlib.sha256(data).hexdigest() != record['sha256']:
            raise ValueError(f'Divergência com o manifesto: {name}')
        path = args.destino / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as fp:
            fp.write(data)
        access, modified = (dt.datetime.fromisoformat(record[key]).timestamp() for key in ('access_utc', 'modified_utc'))
        os.utime(path, (access, modified))
        generated.add(name)

    # Grupos exatos, negativos, fronteiras e paginação do gerador histórico.
    for g in range(16):
        n=2*2**20+g*127
        seed=(f'CLEAR-CONTROLLED-GROUP-{g:03d}|'.encode())
        block=(seed*((n+len(seed)-1)//len(seed)))[:n]
        for copy in range(3):
            add(Path('02_Duplicatas_exatas')/f'Grupo_{g:02}'/f'documento_{copy+1}.txt',block,case=f'Exact group {g}, member {copy+1}')
    # Same size, different bytes must not be mistaken for exact duplicates.
    for i in range(24):
        seed=f'UNIQUE-SAME-SIZE-{i:04d}|'.encode();n=64*1024
        add(Path('03_Mesmo_tamanho_conteudo_distinto')/f'planilha_{i:02}.csv',(seed*((n+len(seed)-1)//len(seed)))[:n],case='Same length but unique contents')
    for i in range(8):
        add(Path('04_Vazios')/f'vazio_{i:02}.txt',case='Empty file',old_days=400 if i==0 else 3)
    add(Path('04_Vazios')/'vazio_com_sobreposicao.tmp',case='Empty + temporary + old',old_days=400)
    for name in ['~$Resumo.xlsx','rascunho.tmp','copia.BAK','arquivo.backup']:
        add(Path('05_Temporarios_backup')/name,('SAFE CONTROLLED NAME PATTERN: '+name).encode(),case='Temporary/backup name pattern')
    for name in ['backup_importante.txt','temporario_documentado.csv','rascunho.tmp.txt']:
        add(Path('05_Temporarios_backup')/'Negativos'/name,('UNIQUE NEGATIVE: '+name).encode(),case='Negative name pattern')
    for days,label in [(181,'antigo'),(180,'limite_exato'),(179,'recente'),(0,'atual')]:
        add(Path('06_Datas')/(label+'.txt'),('TEMPORAL CASE '+label).encode(),old_days=days,case='Temporal boundary: '+label)
    for n,label in [(LIMIT-1,'abaixo'),(LIMIT,'igual'),(LIMIT+1,'acima')]:
        seed=('BOUNDARY '+label+'|').encode()
        add(Path('07_Tamanhos')/(label+'.txt'),(seed*((n+len(seed)-1)//len(seed)))[:n],case='Custom limit: '+label)
    for name in [' documento.txt','arquivo_vti_2026.txt','documento#2026%.txt','relatório_ação_日本語.txt']:
        add(Path('08_Nomes')/name,('NAME CASE '+name).encode(),case='Name/Unicode boundary')
    add(Path('08_Nomes')/'pasta_vti_'/'arquivo_normal.txt',b'FOLDER-LEVEL-ONLY',case='Incompatible directory, normal child basename')
    deep=Path('09_Hierarquia')
    for i in range(12):deep=deep/f'Nivel_{i:02}'
    add(deep/'projeto.txt',b'DEEP HIERARCHY UNIQUE',case='Nested hierarchy')
    # >200 rows ensure pagination. Actual file count remains comfortably <10,000.
    for i in range(420):
        add(Path('10_Paginacao')/f'Lote_{i%7:02}'/f'registro_{i:04}.csv',f'id;setor;observacao\n{i};Controle;Linha unica {i}\n'.encode(),case='Pagination unique row')
    if generated != expected.keys():
        raise ValueError('O conjunto gerado difere do manifesto sintético.')
    print(f'{len(generated)} arquivos sintéticos gerados.')


if __name__ == '__main__':
    main()
