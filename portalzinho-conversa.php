<?php
declare(strict_types=1);
if(!defined('PLZ_AUTH_CONTEXT')){http_response_code(404);exit;}
const PLZ_QUOTA_TEXT='Hoje você esgotou seu limite de perguntas. Volte amanhã! Tchau!';
function plzStyleValue(mixed $value):?string {
    return is_string($value)&&in_array($value,['more','less','none'],true)?$value:null;
}
function plzStyleCommand(string $question):?string {
    $q=trim(preg_replace('/\s+/',' ',norm($question)));
    // Explicit requests for a conversational style only. Never treat an ordinary news question as a preference.
    $q=preg_replace('/^(?:por favor |portalzinho |ei )+/','',$q);
    $q=preg_replace('/(?: por favor| beleza| ta bom)$/','',$q);
    if(!preg_match('/\bemojis?\b/',$q))return null;
    $intro='(?:(?:converse|conversa|fale|fala|responda|responde|escreva|escreve)(?: comigo)?(?: usando| com| em)? |(?:use|usa|coloque|coloca|quero) )?';
    if(preg_match('/^'.$intro.'(?:mais|bastante|muitos|muitas|varios|varias|muito) emojis?$/',$q))return 'more';
    if(preg_match('/^'.$intro.'(?:menos|poucos|poucas) emojis?$/',$q))return 'less';
    if(preg_match('/^(?:'.$intro.'sem emojis?|(?:nao use|nao usa|nao coloque|nao coloca|nao quero) emojis?)$/',$q))return 'none';
    return null;
}
function plzOutsideAction(string $question):bool {
    $q=trim(preg_replace('/\s+/',' ',norm($question)));
    $q=preg_replace('/^(?:por favor |portalzinho |voce pode |pode )+/','',$q);
    if(preg_match('/^(?:publique|publica|apague|exclua|delete|compre|compra|pague|paga|transfira|transfere|ligue|liga)\b/',$q))return true;
    return (bool)preg_match('/^(?:envie|envia|mande|manda|compartilhe|compartilha)\b.*\b(?:whatsapp|email|e mail|instagram|facebook|sms)\b/',$q);
}
function plzSensitive(string $q,string $a):bool {
    $n=norm($q.' '.$a);
    return (bool)preg_match('/\b(?:mort[eo]s?|falec\w*|ferid\w*|vitim\w*|acident\w*|desab\w*|trag[eé]d\w*|tempor\w*|alerta\w*|urgente\w*|enchent\w*|alag\w*|apagao\w*|incendi\w*|polic\w*|crime\w*|viol[ea]\w*|perig\w*|emerg[ea]\w*|luto|doenc\w*|hospital\w*|desaparec\w*|assalt\w*|roub\w*|abus\w*|denuncia\w*|sem energia|sem luz)\b/u',$n);
}
function plzStyleText(string $text,?string $style,string $question):string {
    if($style===null)return $text;
    // Do not add playful decoration to delicate facts; preserve factual text.
    if($style==='more'){
        if(plzSensitive($question,$text)||preg_match('/\b(?:nao posso|nao consegui|nao sei|nao tenho)\b/',norm($text)))return $text;
        $count=preg_match_all('/\p{Extended_Pictographic}/u',$text);
        if($count===false||$count>=3)return $text;
        foreach(['📰','📍','💬'] as $icon){if($count>=3)break;if(!str_contains($text,$icon)){$text.=' '.$icon;$count++;}}
        return $text;
    }
    // Remove emoji glyphs (not digits, punctuation, addresses or factual numbers).
    if($style==='none'||$style==='less'){
        $seen=false;
        $text=preg_replace_callback('/(?:\p{Extended_Pictographic}|[\x{1F1E6}-\x{1F1FF}])(?:[\x{FE0F}\x{FE0E}\x{1F3FB}-\x{1F3FF}]|\x{200D}\p{Extended_Pictographic})*/u',static function($m)use($style,&$seen){if($style==='less'&&!$seen){$seen=true;return $m[0];}return '';},$text)??$text;
        return trim(preg_replace('/[ \t]{2,}/',' ',$text));
    }
    return $text;
}
function plzPromoSafe(string $q,string $a):bool {
    if(plzSensitive($q,$a))return false;
    $n=norm($a);
    if(preg_match('/\b(?:nao sei|nao tenho|nao encontrei|nao consegui|nao posso|probleminha|limite|tente novamente)\b/',$n))return false;
    // Conservative allowlist for successful leisure/culture news; never infer permission from arbitrary content.
    return (bool)preg_match('/\b(?:agenda|show\w*|festiv\w*|evento\w*|horoscopo|lazer|musica|cultura|feira\w*|passeio\w*|exposic\w*|entretenimento)\b/',norm($q))
        && (bool)preg_match('/\b(?:agenda|show\w*|festiv\w*|evento\w*|horoscopo|lazer|musica|cultura|feira\w*|passeio\w*|exposic\w*|entretenimento)\b/',$n);
}
