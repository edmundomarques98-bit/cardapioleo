# Cardápio de Natal · Léo Cozinha Artesanal

Site de pedidos do Cardápio de Natal. O cliente escolhe os produtos, monta o pedido e envia tudo formatado pelo WhatsApp.

## Configurar o WhatsApp

No `index.html`, procure por `WHATSAPP_NUMERO` e coloque o número com 55 + DDD, só números:

```js
const WHATSAPP_NUMERO = "5588999999999";
```

Se ficar vazio, o WhatsApp abre e o cliente escolhe o contato.

## Editar produtos e preços

Tudo fica no bloco `MENU` dentro do `index.html`. As fotos estão em `assets/img/`.

## Publicar

É um site estático (HTML + imagens). Dá para subir em GitHub Pages, Netlify ou Vercel sem build.
