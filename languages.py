"""The codes page in Bangla, Hindi, Portuguese and Indonesian: index.html with its own English sentences swapped."""
import re
from codespage import SITE

LANGS = {"bn": "বাংলা", "hi": "हिन्दी", "pt": "Português", "id": "Indonesia"}
# English as it stands in index.html: (bn, hi, pt, id)
T = {
    "FC Mobile Codes (Working Redeem Codes Today) | FMM": ("FC Mobile কোড (আজকের চালু রিডিম কোড) | FMM", "FC Mobile कोड (आज के चालू रिडीम कोड) | FMM", "Códigos FC Mobile (códigos ativos hoje) | FMM", "Kode FC Mobile (Kode Redeem Aktif Hari Ini) | FMM"),
    "Working FC Mobile redeem codes and rewards, checked all day by FC Mobile Mania (FMM). Copy a code, redeem it on EA, see which ones expired.": ("FC Mobile-এর চালু রিডিম কোড ও পুরস্কার, সারাদিন চেক করা হয়। কোড কপি করে EA-তে রিডিম করুন।", "FC Mobile के चालू रिडीम कोड और इनाम, पूरे दिन जांचे जाते हैं। कोड कॉपी करें और EA पर रिडीम करें।", "Códigos ativos do FC Mobile e suas recompensas, verificados o dia todo. Copie o código e resgate no site da EA.", "Kode redeem FC Mobile yang aktif dan hadiahnya, dicek sepanjang hari. Salin kode lalu redeem di situs EA."),
    "Redeem codes<": ("রিডিম কোড<", "रिडीम कोड<", "Códigos<", "Kode redeem<"),
    " live</span>": ("টি চালু</span>", " चालू</span>", " ativos</span>", " aktif</span>"),
    "Redeem on EA ➜": ("EA-তে রিডিম করুন ➜", "EA पर रिडीम करें ➜", "Resgatar na EA ➜", "Redeem di EA ➜"),
    ">Copy<small>+ open EA</small>": (">কপি<small>+ EA খুলুন</small>", ">कॉपी<small>+ EA खोलें</small>", ">Copiar<small>+ abrir EA</small>", ">Salin<small>+ buka EA</small>"),
    "> I used this<": ("> ব্যবহার করেছি<", "> इस्तेमाल कर लिया<", "> Já usei<", "> Sudah dipakai<"),
    ">Added ": (">যোগ হয়েছে ", ">जोड़ा गया ", ">Adicionado ", ">Ditambahkan "),
    ">Expired ": (">মেয়াদ শেষ ", ">समाप्त ", ">Expirou ", ">Berakhir "),
    ">Expired<": (">মেয়াদ শেষ<", ">समाप्त<", ">Expirado<", ">Berakhir<"),
    ">NEW<": (">নতুন<", ">नया<", ">NOVO<", ">BARU<"),
    "📸 Join our Instagram channel": ("📸 আমাদের Instagram চ্যানেলে যোগ দিন", "📸 हमारे Instagram चैनल से जुड़ें", "📸 Entre no nosso canal do Instagram", "📸 Gabung channel Instagram kami"),
    "⚽ Players and Cards ➜": ("⚽ প্লেয়ার ও কার্ড ➜", "⚽ खिलाड़ी और कार्ड ➜", "⚽ Jogadores e cartas ➜", "⚽ Pemain dan Kartu ➜"),
    "<h2>Help</h2>": ("<h2>সাহায্য</h2>", "<h2>मदद</h2>", "<h2>Ajuda</h2>", "<h2>Bantuan</h2>"),
    "How to redeem a code, step by step": ("কোড রিডিম করার নিয়ম, ধাপে ধাপে", "कोड कैसे रिडीम करें, एक-एक कदम", "Como resgatar um código, passo a passo", "Cara redeem kode, langkah demi langkah"),
    "Tap <b>Copy</b> next to a code. EA's page opens by itself.": ("কোডের পাশে <b>কপি</b> চাপুন। EA-র পেজ নিজে থেকেই খুলবে।", "कोड के पास <b>कॉपी</b> दबाएं। EA का पेज अपने आप खुलेगा।", "Toque em <b>Copiar</b> ao lado do código. A página da EA abre sozinha.", "Ketuk <b>Salin</b> di samping kode. Halaman EA terbuka sendiri."),
    "Log in with the <b>same EA account</b> that is linked in your game.": ("গেমে যে <b>EA অ্যাকাউন্ট</b> যুক্ত আছে, সেটি দিয়েই লগ ইন করুন।", "गेम से जुड़े <b>उसी EA अकाउंट</b> से लॉग इन करें।", "Entre com a <b>mesma conta EA</b> vinculada ao seu jogo.", "Masuk dengan <b>akun EA yang sama</b> yang terhubung ke game kamu."),
    "Paste the code and press <b>Redeem</b>.": ("কোড পেস্ট করে <b>Redeem</b> চাপুন।", "कोड पेस्ट करें और <b>Redeem</b> दबाएं।", "Cole o código e toque em <b>Redeem</b>.", "Tempel kode lalu tekan <b>Redeem</b>."),
    "Open FC Mobile and collect the reward from your <b>mailbox</b>.": ("FC Mobile খুলে <b>মেইলবক্স</b> থেকে পুরস্কার নিন।", "FC Mobile खोलें और <b>मेलबॉक्स</b> से इनाम लें।", "Abra o FC Mobile e pegue a recompensa na <b>caixa de correio</b>.", "Buka FC Mobile dan ambil hadiah dari <b>kotak surat</b>."),
    "Code not working?": ("কোড কাজ করছে না?", "कोड काम नहीं कर रहा?", "O código não funciona?", "Kode tidak berfungsi?"),
    "<b>Expired:</b> codes only work for a few days. The red ones are over.": ("<b>মেয়াদ শেষ:</b> কোড মাত্র কয়েক দিন চলে। লাল কোডগুলোর মেয়াদ শেষ।", "<b>समाप्त:</b> कोड कुछ ही दिन चलते हैं। लाल वाले खत्म हो चुके हैं।", "<b>Expirado:</b> os códigos duram poucos dias. Os vermelhos já acabaram.", "<b>Berakhir:</b> kode hanya berlaku beberapa hari. Yang merah sudah habis."),
    "<b>Already used:</b> most codes work once per account.": ("<b>আগে ব্যবহার করা:</b> বেশির ভাগ কোড এক অ্যাকাউন্টে একবারই চলে।", "<b>पहले ही इस्तेमाल:</b> ज़्यादातर कोड एक अकाउंट पर एक बार चलते हैं।", "<b>Já usado:</b> a maioria dos códigos funciona uma vez por conta.", "<b>Sudah dipakai:</b> kebanyakan kode hanya sekali per akun."),
    "<b>Wrong account:</b> log in on EA with the account that is linked in your game. No linked account? Link one in the game settings first.": ("<b>ভুল অ্যাকাউন্ট:</b> গেমে যুক্ত অ্যাকাউন্ট দিয়েই EA-তে লগ ইন করুন। যুক্ত না থাকলে আগে গেমের সেটিংসে যুক্ত করুন।", "<b>गलत अकाउंट:</b> गेम से जुड़े अकाउंट से ही EA पर लॉग इन करें। जुड़ा नहीं है? पहले गेम की सेटिंग में जोड़ें।", "<b>Conta errada:</b> entre na EA com a conta vinculada ao jogo. Não tem? Vincule uma nas configurações do jogo.", "<b>Akun salah:</b> masuk ke EA dengan akun yang terhubung ke game. Belum ada? Hubungkan dulu di pengaturan game."),
    "<b>Typing mistake:</b> use the Copy button, no spaces before or after.": ("<b>টাইপে ভুল:</b> কপি বাটন ব্যবহার করুন, আগে-পরে ফাঁকা রাখবেন না।", "<b>टाइपिंग की गलती:</b> कॉपी बटन इस्तेमाल करें, आगे-पीछे खाली जगह न छोड़ें।", "<b>Erro de digitação:</b> use o botão Copiar, sem espaços antes ou depois.", "<b>Salah ketik:</b> pakai tombol Salin, tanpa spasi di depan atau belakang."),
    "<b>No reward yet:</b> restart the game and check your mailbox.": ("<b>পুরস্কার আসেনি:</b> গেম বন্ধ করে আবার চালু করুন, তারপর মেইলবক্স দেখুন।", "<b>इनाम नहीं मिला:</b> गेम दोबारा खोलें और मेलबॉक्स देखें।", "<b>Sem recompensa:</b> reinicie o jogo e veja a caixa de correio.", "<b>Hadiah belum masuk:</b> mulai ulang game dan cek kotak surat."),
    "Still stuck? ": ("এখনও হচ্ছে না? ", "अब भी नहीं हुआ? ", "Ainda com problema? ", "Masih gagal? "),
    "Watch our video guide on Instagram": ("Instagram-এ আমাদের ভিডিও দেখুন", "Instagram पर हमारा वीडियो देखें", "Veja nosso vídeo no Instagram", "Tonton video panduan kami di Instagram"),
    "<h2>Newest posts</h2>": ("<h2>নতুন পোস্ট</h2>", "<h2>नई पोस्ट</h2>", "<h2>Posts mais recentes</h2>", "<h2>Postingan terbaru</h2>"),
    "<h2>Partners</h2>": ("<h2>পার্টনার</h2>", "<h2>पार्टनर</h2>", "<h2>Parceiros</h2>", "<h2>Partner</h2>"),
    "Creators we post with": ("যাদের সাথে আমরা পোস্ট করি", "जिनके साथ हम पोस्ट करते हैं", "Criadores que postam com a gente", "Kreator yang posting bareng kami"),
    "Work with FMM": ("FMM-এর সাথে কাজ করুন", "FMM के साथ काम करें", "Trabalhe com a FMM", "Kerja sama dengan FMM"),
    "Creator? We can post together on Instagram and YouTube. Shop or brand? We can show you to FC Mobile players.": ("ক্রিয়েটর? আমরা Instagram ও YouTube-এ একসাথে পোস্ট করতে পারি। দোকান বা ব্র্যান্ড? আমরা আপনাকে FC Mobile প্লেয়ারদের কাছে তুলে ধরতে পারি।", "क्रिएटर हैं? हम Instagram और YouTube पर साथ पोस्ट कर सकते हैं। दुकान या ब्रांड? हम आपको FC Mobile खिलाड़ियों तक पहुंचा सकते हैं।", "É criador? Podemos postar juntos no Instagram e no YouTube. Loja ou marca? Mostramos você aos jogadores de FC Mobile.", "Kreator? Kita bisa posting bareng di Instagram dan YouTube. Toko atau brand? Kami bisa mengenalkanmu ke pemain FC Mobile."),
    "Message us on Instagram": ("Instagram-এ মেসেজ দিন", "Instagram पर मैसेज करें", "Fale com a gente no Instagram", "Kirim pesan di Instagram"),
    "<h2>Follow FMM</h2>": ("<h2>FMM-কে ফলো করুন</h2>", "<h2>FMM को फॉलो करें</h2>", "<h2>Siga a FMM</h2>", "<h2>Ikuti FMM</h2>"),
    " followers<": (" ফলোয়ার<", " फॉलोअर<", " seguidores<", " pengikut<"),
    "New codes first": ("নতুন কোড সবার আগে", "नए कोड सबसे पहले", "Códigos novos primeiro", "Kode baru lebih dulu"),
    "Join the players": ("প্লেয়ারদের সাথে যোগ দিন", "खिलाड़ियों से जुड़ें", "Junte-se aos jogadores", "Gabung para pemain"),
    "Daily Shorts": ("প্রতিদিন Shorts", "रोज़ Shorts", "Shorts todo dia", "Shorts tiap hari"),
    "Not affiliated with EA.": ("EA-র সাথে সম্পর্কিত নয়।", "EA से संबंधित नहीं।", "Sem vínculo com a EA.", "Tidak berafiliasi dengan EA."),
}
NAV = {"Codes": ("কোড", "कोड", "Códigos", "Kode"), "Cards": ("কার্ড", "कार्ड", "Cartas", "Kartu"), "Play": ("খেলা", "खेलें", "Jogar", "Main"), "Guide": ("গাইড", "गाइड", "Guia", "Panduan")}


def links(now):
    return '<div class="langs">' + "".join(f'<a href="{"./" if k == "en" else k + ".html"}" lang="{k}" hreflang="{k}"{" aria-current=\"true\"" if k == now else ""}>{n}</a>' for k, n in {"en": "English", **LANGS}.items()) + "</div>"


def alternates():
    return "".join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{"" if k in ("en", "x-default") else k + ".html"}">' for k in ("en", *LANGS, "x-default"))


def pages(english):
    """{file: html} for all languages. A sentence that changed in English stays English and is printed, never a broken page."""
    out = {"index.html": english.replace("</head>", alternates() + "</head>", 1).replace("<footer>", links("en") + "<footer>", 1)}
    missing = [k for k in T if k not in english and not re.match(r">Expired|>NEW|> live|>Added|> I used|>Copy<| followers<|<h2>Newest", k)]
    if missing:
        print("::warning::not translated:", missing)
    for i, k in enumerate(LANGS):
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", english, flags=re.S)
        for a, t in sorted(T.items(), key=lambda x: -len(x[0])):
            s = s.replace(a, t[i])
        for a, t in NAV.items():
            s = s.replace(f">{a}</a>", f">{t[i]}</a>", 1)
        s = s.replace('<html lang="en">', f'<html lang="{k}">').replace(f'<link rel="canonical" href="{SITE}">', f'<link rel="canonical" href="{SITE}{k}.html">').replace(f'og:url" content="{SITE}"', f'og:url" content="{SITE}{k}.html"')
        out[k + ".html"] = s.replace("</head>", alternates() + "</head>", 1).replace("<footer>", links(k) + "<footer>", 1)
    return out
