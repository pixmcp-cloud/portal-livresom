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
                'autor'=>$author, 'slug'=>$slug, 'tema'=>$tema,
                'titulo'=>pro_text($d['title'] ?? '', 240),
                'subtitulo'=>pro_text($d['subtitle'] ?? '', 400),
                'texto'=>pro_text($d['body'] ?? '', 100000, true),
                'legenda'=>pro_text($d['caption'] ?? '', 400),
                'credito'=>pro_text($d['credit'] ?? '', 240),
                'foto'=>'images/'.$author.'-'.$slug.'.'.$ext,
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
    pro_need(pro_column_direct_qa($base),'Publicação direta ainda indisponível.');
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
        $entry['saved_revision'] = (int)$revision + 1;
    }
    pro_stage_column($base,$user,$authors,$entry['saved_id'],$entry['saved_revision']);
    return $entry['saved_id'];
}
