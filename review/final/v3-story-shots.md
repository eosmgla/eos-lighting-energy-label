# V3 — القصة الكاملة ٥٠ ثانية (نسخة مراجعة، مش للنشر)

الملف: `review/final/lamp-awareness-50s-v3-story.mp4` — 1080×1920، 24 fps، H.264 + AAC، 50.000 ث،
‎−16.1 LUFS، ذروة ‎−1.2 dBTP، صفر أخطاء فك ترميز.
البناء: `review/final/build-v3.sh` + `review/final/render_v3.py`.

## جمل الراوي (من `assets/voiceover/v3/lamp_energy_card_vo.wav` بس، من غير تسريع)

| المقطع | الجملة | في التسجيل (ث) | في الفيديو (ث) |
|---|---|---|---|
| A | كانت بعشرة جنيه، حلو. بس لما باظت، رجعت تشتري لمبة تاني. | 0.00–5.26 | 4.95–10.21 |
| B | ولو التانية باظت، هتدفع تالت. ساعتها احسب اللي دفعته كله، مش سعر أول لمبة. | 5.89–12.14 | 11.00–17.25 |
| C | ممكن تدفع زيادة بسيطة في لمبة تعيش معاك أطول، وتوفّر على نفسك مشوار وتغيير كل شوية. | 12.82–19.00 | 18.60–24.78 |
| D | قبل ما تدفع، قول للبياع: ورّيني بطاقة كفاءة الطاقة. أنهي لمبة تدي نفس النور وتستهلك كهربا أقل. | 19.47–27.71 | 25.60–33.84 |
| E | وخليه يمسح المربع اللي على البطاقة قدامك. هيفتح موقع الهيئة، ويورّيك إن البيانات بتاعة نفس اللمبة. | 28.22–35.07 | 35.00–41.85 |
| F | قبل ما تشتري لمبة، اطلب تشوف بطاقتها. | 35.60–38.34 | 43.50–46.24 |

الجملة الأولى اتراجعت قبل التركيب: واضحة، بتبدأ بعد «جنيه» بتاعة البياع (4.84) بـ0.11 ث.
السكتات بين المقاطع في الفيديو: 0.79 / 1.35 / 0.82 / 1.16 / 1.65 ث (كلها عند نقلة مشهد)، وداخل كل مقطع
سكتات الراوي الأصلية زي ما هي.

## المونتاج الفعلي

| من–إلى (ث) | المشهد | المصدر |
|---|---|---|
| 0.00–5.08 | الهوك: البياع بينادي، اللمبة بتفرقع وتطفي | `assets/new-footage/hook.mp4` فريمات 0–121 + نداء البياع + الفرقعة (زي V2 بالظبط) |
| 5.08–10.30 | ماكرو: المحروقة بتطلّع آخر وهج ودخان، الكاميرا بتتحرك، فوكس بيتنقل، والسليمة تنوّر عند «رجعت تشتري» (8.81) | رسم متحرك (عليه «مشهد توضيحي») |
| 10.30–12.45 | **لقطة ناقصة ١** | — |
| 12.45–13.91 | **لقطة ناقصة ٢** (قطعية على الإيد وهي بتدفع تاني، عند «هتدفع تالت») | — |
| 13.91–18.20 | **لقطة ناقصة ٣** + عنوان «كام مرة هتشتريها؟» | — |
| 18.20–20.24 | **لقطة ناقصة ٤** | — |
| 20.24–24.90 | **لقطة ناقصة ٥** | — |
| 24.90–26.70 | العربية والبياع والزبون | `hook.mp4` فريمات 2–48 (لقطة حقيقية) |
| 26.70–28.09 | **لقطة ناقصة ٦** | — |
| 28.09–30.45 | البطاقة الأصلية بتتقلب قدّام الكاميرا (عند «ورّيني») + «بصّ على البطاقة» | صورة البطاقة الأصلية |
| 30.45–34.30 | **لقطة ناقصة ٧** | — |
| 34.30–37.88 | **لقطة ناقصة ٨** (المسح، صوت الكاميرا 35.52) | — |
| 37.88–41.95 | الموبايل بيطلع من مكان الكود، صفحة الهيئة الحقيقية بتنزل، العلامة والموديل بيتعلّموا ويتطابقوا مع الموديل على البطاقة 30W-T100 (من غير رقم الاستهلاك) | `page-capture-eos-7839.png` |
| 41.95–46.60 | **لقطة ناقصة ٩** | — |
| 46.60–50.00 | شعار الوزارة وشعار الهيئة الأصليين | `assets/branding/52986.jpg`، `assets/branding/48774(1).png` |

المؤثرات (تحت الصوت): أزيز خفيف بعد الفرقعة 5.0، كبسة مفتاح + دفء النور 8.74، خشخشة فلوس 12.40، كرتونة 24.95،
ووش قلب البطاقة 27.90، صوت كاميرا 35.52، تنبيه فتح الصفحة 37.80، كبسة مفتاح 43.10، ووش الشعارات 46.45.

## اللقطات الناقصة — برومبتات Flow

قواعد مشتركة (حطها في آخر كل برومبت):
`Vertical 9:16, photorealistic live action, natural Egyptian everyday setting, natural hands with five fingers, shallow depth of field, warm practical light, handheld but steady, no text, no captions, no logos, no brand names, no price tags, no numbers, no on-screen graphics, no speech, no music.`

ملاحظة: في كل اللقطات اللي فيها لمبة، خلّيها لمبة LED بيضا شكل كمثرى زي اللي في الهوك.

**١ — من 10.30 لـ 12.45 (2.2 ث)** — «ولو التانية باظت»
> Close-up on a worn wooden shop counter at dusk. A man's hand places a burned-out white LED bulb (blackened inside) on the counter, then slides folded Egyptian paper money forward toward the seller's open hand. Slow push-in.

**٢ — من 12.45 لـ 13.91 (1.5 ث)** — «هتدفع تالت» (قطعية مطابقة للقطة ١)
> Exact same framing and lighting as a previous counter shot: the same man's hand slides folded paper money forward again, a little more hesitant, the seller's hand takes it. Locked-off camera so it match-cuts with the previous shot.

**٣ — من 13.91 لـ 18.20 (4.3 ث)** — «احسب اللي دفعته كله، مش سعر أول لمبة»
> Top-down shot on a wooden table: two burned-out white LED bulbs lying next to a new boxed bulb (plain unbranded box). A hand places folded paper money in a small pile next to them, one note after another. Slow overhead drift.

**٤ — من 18.20 لـ 20.24 (2.0 ث)** — «ممكن تدفع زيادة بسيطة»
> Inside a small Egyptian lighting shop with shelves of plain unbranded bulb boxes. A customer's hands hold two bulb boxes side by side, compare them, put one back and keep the other. Medium close-up, gentle dolly.

**٥ — من 20.24 لـ 24.90 (4.7 ث)** — «في لمبة تعيش معاك أطول، وتوفّر مشوار»
> Evening in a modest Egyptian home. A hand screws a white LED bulb into a desk lamp and switches it on; the desk lights up with clean white light. Then a calm wide shot of the same person sitting down to work under the lamp.

**٦ — من 26.70 لـ 28.09 (1.4 ث)** — «قول للبياع: ورّيني…»
> At a street vendor's cart at dusk, the young customer points at a bulb box; the vendor picks the box up and turns it around toward the customer to show its back side. Over-the-shoulder from the customer, the box back is blank/unreadable.

**٧ — من 30.45 لـ 34.30 (3.9 ث)** — «أنهي لمبة تدي نفس النور وتستهلك كهربا أقل»
> The vendor holds two bulb boxes side by side toward the customer; the customer leans in and looks from one box to the other, nodding slowly. Medium shot at the cart, warm street lights in bokeh. The box faces are blank/unreadable.

**٨ — من 34.30 لـ 37.88 (3.6 ث)** — «وخليه يمسح المربع اللي على البطاقة قدامك»
> Close-up over the vendor's shoulder: he holds a smartphone with the camera open above the back of a bulb box, centering on a small square code; the customer watches beside him. The phone screen shows only a blurry camera view, no readable text.

**٩ — من 41.95 لـ 46.60 (4.7 ث)** — «قبل ما تشتري لمبة، اطلب تشوف بطاقتها»
> Night, modest Egyptian living room in darkness. The customer walks in, flips a wall switch; a ceiling LED bulb turns on and the room fills with clean white light. He glances up at it with a small satisfied look. Slow push-in.

بعد ما توصل اللقطات: تتحط مكان الشرائح بنفس الأوقات، والصوت يفضل زي ما هو.
