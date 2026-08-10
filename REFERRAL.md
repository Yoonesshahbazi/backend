# رفرال خروجی و ترکر تبدیل شریک

## شمارش کلیک (ورود واقعی)

کلیک فقط وقتی شمرده می‌شود که مرورگر از ریدایرکت Coremega عبور کند:

1. کاربر (مهمان یا لاگین) روی «مشاهده در فروشگاه» می‌زند  
2. `POST /api/v1/clicks/outbound/` یک intent با وضعیت `pending` می‌سازد و `goUrl` برمی‌گرداند  
   (مهمان: `attributed=false`؛ لاگین: یوزرنیم/تلفن اسنپ‌شات می‌شود)  
3. فرانت تب جدید را با `goUrl` باز می‌کند: `https://api…/go/<token>/`  
4. `GET /go/<token>/` وضعیت را `landed` می‌کند و به URL فروشگاه (با `cm_click=<token>`) ریدایرکت می‌کند  

ادمین فقط `landed` و `converted` را می‌شمارد؛ intentهای ناقص (بلاکر پاپ‌آپ، بسته شدن قبل از لود) شمرده نمی‌شوند.

## پارامتر ترکر روی لینک فروشگاه

روی مقصد همیشه:

```
…?utm_source=coremega&utm_medium=referral&…&cm_click=<token>
```

فروشگاه می‌تواند `cm_click` را در session/سفارش خود نگه دارد.

## پست‌بک تبدیل (خرید / دانلود)

بدون همکاری شریک، دانلود روی سایت ثالث قابل مشاهده نیست. با پست‌بک:

```http
POST /api/v1/clicks/conversion/
Content-Type: application/json

{
  "token": "<cm_click>",
  "event": "purchase",
  "externalRef": "ORDER-123",
  "secret": "<store.postback_secret>"
}
```

| فیلد | توضیح |
|------|--------|
| `token` / `clickId` / `cm_click` | همان شناسهٔ ترکر |
| `event` | `purchase` \| `download` \| `other` |
| `externalRef` | اختیاری؛ شماره سفارش شریک |
| `secret` | اگر در ادمین برای فروشگاه `postback_secret` ست شده باشد الزامی است (یا هدر `X-Postback-Secret`) |

پاسخ موفق: `{ "ok": true, "status": "converted", "conversionEvent": "purchase" }`

## تنظیم در ادمین

- فروشگاه‌ها → «رمز پست‌بک تبدیل»
- کلیک‌ها → تب‌های ورود / تبدیل شریک
