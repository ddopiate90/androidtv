# Live TV Unificada — patch experimental v0.1

**Fork experimental. Não instala por cima da versão oficial.**

A compilação deste fork está disponível no GitHub Actions; quando passar, faça o download do artefato `live-tv-unificada-apk`. A primeira versão não inclui módulos opcionais de torrent, prévia de busca e conversão Dolby Vision. O player Media3 e os recursos principais continuam no projeto. Os builds de debug podem ter assinaturas diferentes entre execuções; para instalar um novo build com assinatura diferente, desinstale apenas a cópia experimental.

Base pública: https://github.com/stremio-origin/androidtv
Commit analisado: 2cd347db6b95bf41579a02c5ecb2d44621ac25d4
Licença do projeto-base: GPL-3.0. Preserve os avisos e a licença do projeto original.

## Mudanças
- A aba Todos os canais/A–Z reúne canais pela versão normalizada do nome (case, espaços, acentos, tags HD/FHD/UHD/4K/SD). ESPN e ESPN 2 não se confundem.
- Os IDs nativos de canais equivalentes são buscados nos catálogos dos addons ativos. O endereço-base e a configuração do addon são respeitados.
- A procura automática de streams/preview/failover utiliza as rotas agregadas. Mantêm-se limites e critérios de tentativa existentes.
- Na lista manual de fontes de TV ao vivo, verificam-se URLs HTTP(S) diretas com a rotina de detecção de mídia existente. Somente resultados positivos são publicados; duplicatas com URL e cabeçalhos iguais são descartadas. A verificação acontece em até duas threads; a UI recebe resultados progressivamente. Fontes de mídia externa e protocolos que não são diretamente verificáveis não aparecem nessa lista experimental.
- O app de teste recebe ID Android distinto: app.stremioorigin.tv.unifiedtv; o rótulo do launcher é Live TV Unificada — Teste. A consulta automática de atualizações oficiais fica desabilitada nessa versão.
- Filmes e séries permanecem com o fluxo de fontes original.

## Aplicar e testar
O patch já está aplicado neste fork. Rode:
    python3 tests/test_live_unified.py .

O teste usa um compilador C no host, funções extraídas do código modificado e dados sintéticos. Ele NÃO equivale à compilação do app, a teste de decodificação real ou a teste de rede/TV.

## Compilação (ainda pendente)
Os scripts originais, no commit analisado, usam o Android SDK 36, NDK 27.2.12479018, Gradle 8.11.1 e JDK 17–23, além de SDL2, curl e mbedTLS. O caminho darwin-x86_64 e a seleção de JDK são específicos de macOS. Em Linux/Windows é preciso preparar/adaptar o ambiente de compilação sem remover verificações do projeto.
Com o ambiente original corretamente provisionado, os scripts são:
    tools/androidtv/build-deps.sh arm64-v8a
    tools/androidtv/build-deps.sh armeabi-v7a
    tools/build.sh atv-arm64
    tools/build.sh atv-armv7
    tools/androidtv/apk.sh debug

Não assine com a identidade do autor. Use chave de teste própria. Não tente recuperar chaves privadas do build original. O NOTICE-keys.md informa que, sem a chave privada original, entradas de perfis seladas ficam intactas e não são lidas pela cópia; isso pode limitar sincronização de perfis. Bibliotecas opcionais (torrents, Dolby Vision, seek-preview) precisam das dependências originais para preservar essas funções.

## Limitações e próximos testes
- A correspondência por nome é conservadora, mas não soluciona apelidos totalmente diferentes ou canais homônimos de regiões distintas; mapeamento explícito pode ser acrescentado depois.
- O agrupamento cobre Todos os canais e A–Z. As abas individuais dos addons ainda mostram seus catálogos.
- O filtro de disponibilidade verifica o conteúdo retornado pelo stream, não a decodificação real. Uma fonte pode mudar de estado depois da verificação; as fontes são reavaliadas quando se reabre a lista. As fontes não verificáveis não são exibidas. Apenas canais/fontes legitimamente acessíveis pelo usuário devem ser usados.
- Preservam-se limites do aplicativo (32 variantes por addon para rotas experimentais; painel de fontes e busca automática têm limites originais). Vários endereços diferentes podem apontar para a mesma transmissão; apenas duplicatas exatas de URL e cabeçalhos são eliminadas.
- Antes de fornecer APK: compilar as duas ABIs, validar assinatura/ID separado, instalar em emulador e testar na TCL C6K com fontes autorizadas, alternância entre canais, favoritos, retorno do player, atualização de addons, navegação e uso de memória. Também verificar regressões em filmes/séries, áudio e HDR.
- As alterações foram geradas contra os arquivos exatos recuperados do GitHub. O patch passou em git apply --check e os testes C isolados passaram. Não houve compilação integral do aplicativo nem teste na TV.
