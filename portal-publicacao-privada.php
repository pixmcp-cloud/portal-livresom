<?php
declare(strict_types=1);
if (!defined('LS_PRO_CONTEXT')) {
    http_response_code(404);
    exit;
}

/**
 * Checkpoint QA only: stores a private, immutable publication request.
 * Caller must use the verified session user and check POST/CSRF.
 * No site writes or publication acknowledgement belong in this module.
 */
/** Slug canônico público por slug do cadastro privado (editor grava
 * 'maikon-cristian'; colunas.json/página/diretório usam 'maikon'). */
function pro_author_canonico(string $author): string
{
    return ['maikon-cristian'=>'maikon'][$author] ?? $author;
}

function pro_stage_column(string $base, array $user, array $authors, string $id, int $revision): array
{
    $author = pro_author($user, $authors);
    $actor = $user['sub'] ?? null;
    pro_need($author !== null && is_string($actor) && preg_match('/^[0-9]{1,64}$/D', $actor) === 1,
        'Conta editorial não autorizada.');
    pro_need(preg_match('/^[a-f0-9]{32}$/D', $id) === 1 && $revision > 0, 'Rascunho inválido.');
    $key = 'publication-'.$id;
    return pro_store($base, 'drafts', function (array $drafts) use ($base, $user, $author, $actor, $id, $revision, $key): array {
        $d = $drafts[$id] ?? null;
        pro_need(is_array($d) && $d['author'] === $author, 'Rascunho não encontrado.');
        return pro_store($base, $key, function (array &$job) use ($user, $author, $actor, $id, $revision, $d): array {
            if ($job !== []) {
                pro_need($job['author'] === $author && $job['revision'] === $revision,
                    'Já há uma solicitação para esta coluna.');
                return ['id' => $id, 'revision' => $revision, 'status' => $job['status']];
            }
            foreach (glob(pro_dir($base).'/publication-*.json') ?: [] as $otherFile) {
                $other = json_decode((string)@file_get_contents($otherFile), true);
                if (!is_array($other) || ($other['id'] ?? '') === $id || ($other['author'] ?? '') !== $author) continue;
                if (mb_strtolower(trim((string)($other['payload']['titulo'] ?? ''))) !== mb_strtolower(trim((string)($d['title'] ?? '')))) continue;
                $otherReceipt = pro_dir($base).'/receipt-'.$other['id'].'.json';
                if (is_file($otherReceipt)) {
                    $r = json_decode((string)file_get_contents($otherReceipt), true);
                    if (($r['status'] ?? '') === 'published' && is_string($r['url'] ?? null)) {
                        $job = ['schema'=>1,'id'=>$id,'author'=>$author,'revision'=>$revision,'status'=>'duplicate','requested_at'=>time(),'duplicate_of'=>$other['id'],'url'=>$r['url']];
                        @file_put_contents(pro_dir($base).'/receipt-'.$id.'.json', json_encode(['schema'=>1,'status'=>'duplicate_of','id'=>$id,'revision'=>$revision,'author'=>$author,'duplicate_of'=>$other['id'],'url'=>$r['url'],'commit_seen'=>$r['commit_seen'] ?? str_repeat('0',40)], JSON_UNESCAPED_UNICODE));
                        return ['id'=>$other['id'],'revision'=>(int)($other['revision'] ?? $revision),'status'=>'duplicate'];
                    }
                }
                if (($other['status'] ?? '') === 'pending') return ['id'=>$other['id'],'revision'=>(int)($other['revision'] ?? $revision),'status'=>'pending'];
            }
            pro_need($d['revision'] === $revision && in_array($d['status'], ['draft','returned','submitted','approved'], true),
                'O rascunho mudou. Reabra antes de publicar.');
            $tema = pro_theme($author, $d['tema'] ?? '', true, pro_admin($user));
            $source = $d['photo']['data'] ?? '';
            pro_need(is_string($source) && strlen($source) <= 4 * intdiv(PRO_PHOTO_MAX_BYTES + 2, 3), 'Foto inválida.');
            $bytes = base64_decode($source, true);
            pro_need(is_string($bytes) && $bytes !== '', 'Envie uma foto para publicar.');
            $photo = pro_photo($bytes);
            $ext = ['image/jpeg'=>'jpg','image/png'=>'png','image/webp'=>'webp'][$photo['mime']];
            $slug = 'coluna-'.$id;
            $payload = [
                'autor'=>pro_author_canonico($author), 'slug'=>$slug, 'tema'=>$tema,
                'titulo'=>pro_text($d['title'] ?? '', 240),
                'subtitulo'=>pro_text($d['subtitle'] ?? '', 400),
                'texto'=>pro_text($d['body'] ?? '', 100000, true),
                'legenda'=>pro_text($d['caption'] ?? '', 400),
                'credito'=>pro_text($d['credit'] ?? '', 240),
                'foto'=>'images/'.pro_author_canonico($author).'-'.$slug.'.'.$ext,
            ];
            $job = [
                'schema'=>1, 'id'=>$id, 'author'=>$author, 'revision'=>$revision,
                'status'=>'pending', 'requested_at'=>time(),
                'audit'=>['actor'=>$actor, 'operation'=>'request_publish'],
                'payload'=>$payload, 'image'=>$photo, 'image_sha256'=>hash('sha256', $bytes),
            ];
            return ['id' => $id, 'revision' => $revision, 'status' => 'pending'];
        }, true);
    });
}

/** QA: opt in on an isolated runtime only; the production route remains unchanged. */
function pro_column_direct_qa(string $base): bool
{
    return getenv('LS_COLUMN_DIRECT_QA') === '1' && is_file($base.'/column-direct-qa.enabled');
}

function pro_column_production(string $base): bool
{
    $root='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';
    $flag=$root.'/column-direct-production.enabled';
    return $base===$root && !is_link($flag) && is_file($flag);
}

function pro_column_direct_enabled(string $base): bool
{
    return pro_column_direct_qa($base)||pro_column_production($base);
}

function pro_column_public_url(string $base, array $draft): ?string
{
    if(!pro_column_production($base))return null;
    $id=$draft['id']??'';
    $author=$draft['author']??'';
    if(!is_string($id)||!preg_match('/^[a-f0-9]{32}$/D',$id)||!is_string($author)||!preg_match('/^[a-z0-9][a-z0-9-]{0,60}$/D',$author))return null;
    $path=pro_dir($base).'/receipt-'.$id.'.json';
    if(is_link($path)||!is_readable($path))return null;
    $raw=file_get_contents($path,false,null,0,4097);
    if(!is_string($raw)||strlen($raw)>4096)return null;
    $r=json_decode($raw,true);
    $canonico=pro_author_canonico($author);
    $expected='https://portal.livresom.com/'.$canonico.'/coluna-'.$id.'.html';if(($r['status']??null)==='duplicate_of'&&is_string($r['duplicate_of']??null)&&preg_match('/^[a-f0-9]{32}$/D',$r['duplicate_of']))$expected='https://portal.livresom.com/'.$canonico.'/coluna-'.$r['duplicate_of'].'.html';
    if(!is_array($r)||($r['schema']??null)!==1||!in_array($r['status']??null,['published','duplicate_of'],true)||
       ($r['revision']??null)!==($draft['revision']??null)||($r['id']??null)!==$id||
       pro_author_canonico((string)($r['author']??''))!==$canonico||($r['url']??null)!==$expected||
       !is_string($r['commit_seen']??null)||!preg_match('/^[a-f0-9]{40}$/D',$r['commit_seen']))return null;
    return $expected;
}

function pro_column_pending(string $base, string $id, string $author): bool
{
    if (!preg_match('/^[a-f0-9]{32}$/D', $id)) return false;
    $key = 'publication-'.$id;
    if (!is_file(pro_dir($base).'/'.$key.'.json')) return false;
    return pro_store($base, $key, fn($job) => ($job['author'] ?? null) === $author && ($job['status'] ?? null) === 'pending');
}

/** Called by the authenticated editor after CSRF validation; no network or site writes. */
function pro_request_column_form(string $base, array $user, array $authors, array $post, array $files, array &$tokens): string
{
    pro_need(pro_column_direct_enabled($base),'Publicação direta ainda indisponível.');
    $author = pro_author($user,$authors);
    $actor = $user['sub'] ?? null;
    pro_need($author !== null && is_string($actor) && preg_match('/^[0-9]{1,64}$/D',$actor) === 1,'Conta editorial não autorizada.');
    $token = $post['publish_token'] ?? '';
    pro_need(is_string($token) && preg_match('/^[a-f0-9]{32}$/D',$token) === 1 && isset($tokens[$token]),'Formulário expirado. Reabra antes de publicar.');
    $entry = &$tokens[$token];
    $id = (string)($post['id'] ?? '');
    $revision = (string)($post['revision'] ?? '');
    pro_need($entry['actor'] === $actor && $entry['input_id'] === $id && $entry['input_revision'] === $revision,'Formulário inválido.');
    if (!isset($entry['saved_id'])) {
        pro_text($post['subtitle'] ?? '',400);
        pro_text($post['caption'] ?? '',400);
        pro_text($post['credit'] ?? '',240);
        pro_theme($author,$post['tema'] ?? '',true,pro_admin($user));
        $photo = pro_upload($files);
        if ($photo === null) {
            $retained = $id !== '' && ($post['remove_photo'] ?? '') !== '1' && pro_store($base,'drafts',
                fn($drafts) => isset($drafts[$id]['photo']) && pro_can_edit($user,$drafts[$id],$authors));
            pro_need($retained,'Envie uma foto para publicar.');
        }
        // Saving uses the same optimistic revision check as the regular editor.
        $entry['saved_id'] = pro_save($base,$user,$authors,$post,$photo);
        $entry['saved_revision'] = (int)pro_store($base,'drafts',fn($drafts)=>(int)($drafts[$entry['saved_id']]['revision'] ?? 0));
    }
    $staged = pro_stage_column($base,$user,$authors,$entry['saved_id'],$entry['saved_revision']);
    return $staged['id'];
}

function pro_column_job(string $base, string $id): ?array
{
    if (!preg_match('/^[a-f0-9]{32}$/D', $id)) return null;
    $path = pro_dir($base).'/publication-'.$id.'.json';
    if (is_link($path) || !is_readable($path)) return null;
    $job = json_decode((string)file_get_contents($path), true);
    return is_array($job) ? $job : null;
}
function pro_column_stuck_seconds(string $base, array $draft): int
{
    $job = pro_column_job($base, (string)($draft['id'] ?? ''));
    if (!$job || ($job['status'] ?? '') !== 'pending') return 0;
    if (pro_column_public_url($base, $draft) !== null) return 0;
    return max(0, time() - (int)($job['requested_at'] ?? time()));
}
function pro_column_requeue(string $base, array $user, array $authors, string $id): void
{
    $author = pro_author($user, $authors);
    pro_need($author !== null || pro_admin($user), 'Conta editorial não autorizada.');
    pro_need(preg_match('/^[a-f0-9]{32}$/D', $id) === 1, 'Coluna inválida.');
    pro_store($base, 'publication-'.$id, function (array &$job) use ($author, $user): void {
        pro_need($job !== [] && ($job['status'] ?? '') === 'pending', 'Esta coluna não está aguardando publicação.');
        pro_need(pro_admin($user) || ($job['author'] ?? '') === $author, 'Coluna de outro autor.');
        $job['requested_at'] = time();
        $job['attempts'] = (int)($job['attempts'] ?? 0) + 1;
        $job['requeued_at'] = time();
    }, true);
    @file_put_contents(pro_dir($base).'/publisher-alert.log',
        gmdate('c').' requeue '.$id.' author='.($author ?? 'admin')."\n", FILE_APPEND);
}

/** Catálogo público de colunas (colunas.json na raiz do site). */
function pro_catalogo_colunas(): array
{
    foreach ([dirname(__FILE__).'/colunas.json', ($_SERVER['DOCUMENT_ROOT'] ?? '').'/colunas.json'] as $p) {
        if ($p !== '/colunas.json' && is_readable($p)) {
            $d = json_decode((string)file_get_contents($p), true);
            if (is_array($d['artigos'] ?? null)) return $d['artigos'];
        }
    }
    return [];
}

/** URL pública de um rascunho: recibo publicado ou catálogo (autor+título). */
function pro_draft_public_info(string $base, array $draft, array $catalogo): ?array
{
    $url = pro_column_public_url($base, $draft);
    if ($url !== null) return ['url'=>$url,'data'=>null];
    $autor = pro_author_canonico((string)($draft['author'] ?? ''));
    $titulo = mb_strtolower(trim((string)($draft['title'] ?? '')));
    foreach ($catalogo as $a) {
        if (($a['autor'] ?? '') !== $autor) continue;
        if (mb_strtolower(trim((string)($a['titulo'] ?? ''))) !== $titulo) continue;
        if (is_string($a['url'] ?? null)) return ['url'=>$a['url'],'data'=>$a['data'] ?? null,'slug'=>$a['slug'] ?? null];
    }
    return null;
}

/**
 * Limpeza segura de duplicados (ordem Maikon 29/12/2026): mesmo
 * autor+título+texto => mantém UM (o publicado, se houver; senão o
 * mais recente), arquiva backup privado dos demais, grava recibo
 * duplicate_of, tira job da fila e remove da lista. Nunca apaga
 * único/inédito: grupo de 1 fica intacto (só ganha selo publicado).
 */
function pro_cleanup_duplicates(string $base): array
{
    $catalogo = pro_catalogo_colunas();
    $removed = [];
    pro_store($base, 'drafts', function (array &$drafts) use ($base, $catalogo, &$removed): void {
        $groups = [];
        foreach ($drafts as $id => $d) {
            if (!is_array($d)) continue;
            $key = pro_author_canonico((string)($d['author'] ?? '')).'|'
                .mb_strtolower(trim((string)($d['title'] ?? ''))).'|'
                .hash('sha256', trim((string)($d['body'] ?? '')));
            $groups[$key][] = $id;
        }
        foreach ($groups as $ids) {
            // Marca publicado (selo) mesmo em grupo único.
            $published = [];
            foreach ($ids as $id) {
                $info = pro_draft_public_info($base, $drafts[$id], $catalogo);
                if ($info !== null) {
                    $published[$id] = $info;
                    $drafts[$id]['status'] = 'published';
                    $drafts[$id]['published_url'] = $info['url'];
                    if (!empty($info['data'])) $drafts[$id]['published_data'] = $info['data'];
                }
            }
            if (count($ids) < 2) continue;
            // Mantém: publicado mais antigo (primeira URL) ou mais recente.
            $keep = null;
            foreach ($ids as $id) {
                if (!isset($published[$id])) continue;
                if ($keep === null || (int)($drafts[$id]['created'] ?? 0) < (int)($drafts[$keep]['created'] ?? 0)) $keep = $id;
            }
            if ($keep === null) {
                foreach ($ids as $id) {
                    if ($keep === null || (int)($drafts[$id]['updated'] ?? 0) > (int)($drafts[$keep]['updated'] ?? 0)) $keep = $id;
                }
            }
            foreach ($ids as $id) {
                if ($id === $keep) continue;
                $d = $drafts[$id];
                $backup = pro_dir($base).'/backup-duplicado-'.$id.'-'.gmdate('YmdHis').'.json';
                @file_put_contents($backup, json_encode(
                    ['removido_em'=>gmdate('c'),'motivo'=>'duplicado','duplicate_of'=>$keep,'draft'=>$d],
                    JSON_UNESCAPED_UNICODE));
                @chmod($backup, 0600);
                $receipt = ['schema'=>1,'status'=>'duplicate_of','id'=>$id,
                    'revision'=>(int)($d['revision'] ?? 0),
                    'author'=>pro_author_canonico((string)($d['author'] ?? '')),
                    'duplicate_of'=>$keep,
                    'url'=>$published[$keep]['url'] ?? ($drafts[$keep]['published_url'] ?? ''),
                    'commit_seen'=>str_repeat('0', 40)];
                @file_put_contents(pro_dir($base).'/receipt-'.$id.'.json',
                    json_encode($receipt, JSON_UNESCAPED_UNICODE));
                $jobFile = pro_dir($base).'/publication-'.$id.'.json';
                if (is_file($jobFile)) {
                    @rename($jobFile, pro_dir($base).'/backup-job-duplicado-'.$id.'-'.gmdate('YmdHis').'.json');
                }
                $removed[] = ['id'=>$id,'title'=>(string)($d['title'] ?? ''),
                    'author'=>(string)($d['author'] ?? ''),'duplicate_of'=>$keep];
                unset($drafts[$id]);
            }
        }
    }, true);
    if ($removed !== []) {
        @file_put_contents(pro_dir($base).'/publisher-alert.log',
            gmdate('c').' cleanup-duplicados '.json_encode($removed, JSON_UNESCAPED_UNICODE)."\n",
            FILE_APPEND);
    }
    return $removed;
}
