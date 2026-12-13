package io.github.arukoufx.estantex;

import android.Manifest;
import android.app.Activity;
import android.app.DownloadManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.webkit.JavascriptInterface;
import android.webkit.URLUtil;
import android.widget.Toast;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.DhcpInfo;
import android.net.wifi.WifiManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.inputmethod.EditorInfo;
import android.webkit.CookieManager;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONObject;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Estante X Remoto para Android.
 *
 * Busca en la red de casa las PC con Estante X (pregunta por difusión UDP al puerto 8764, el mismo
 * que usa la aplicación de escritorio) y abre la página del control remoto en un WebView. La sesión
 * se guarda en las cookies, así que el PIN se escribe una sola vez.
 */
public class MainActivity extends Activity {

    private static final int PUERTO_DESCUBRIR = 8764;
    private static final byte[] PREGUNTA = "ESTANTE-X?".getBytes(StandardCharsets.US_ASCII);
    private static final int FONDO = Color.rgb(0x14, 0x10, 0x0c);
    private static final int TEXTO = Color.rgb(0xf3, 0xec, 0xe4);
    private static final int TEXTO2 = Color.rgb(0xa9, 0x9d, 0x90);
    private static final int ACENTO = Color.rgb(0xe7, 0xa6, 0x4f);

    private final Handler principal = new Handler(Looper.getMainLooper());
    private SharedPreferences prefs;
    private WebView web;
    private LinearLayout lista;
    private TextView estado;
    private EditText direccion;
    private boolean enPagina = false;
    private int nNotificacion = 1;
    private static final String CANAL = "avisos";

    /** Un equipo encontrado en la red. */
    private static final class Equipo {
        final String nombre;
        final String direccion;

        Equipo(String nombre, String direccion) {
            this.nombre = nombre;
            this.direccion = direccion;
        }
    }

    @Override
    protected void onCreate(Bundle guardado) {
        super.onCreate(guardado);
        prefs = getSharedPreferences("estante-x", MODE_PRIVATE);
        getWindow().setStatusBarColor(FONDO);
        getWindow().setNavigationBarColor(FONDO);
        prepararNotificaciones();
        crearWeb();
        mostrarInicio();
        buscar();
    }

    // ------------------------------------------------------------------ interfaz

    private int dp(float v) {
        return (int) TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics());
    }

    private GradientDrawable fondoRedondo(int color, int radio) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radio));
        return d;
    }

    private Button boton(int texto, boolean principalBoton) {
        Button b = new Button(this);
        b.setText(texto);
        b.setAllCaps(false);
        b.setTextColor(principalBoton ? Color.rgb(0x1a, 0x0d, 0x03) : TEXTO);
        b.setBackground(fondoRedondo(principalBoton ? ACENTO : Color.rgb(0x2a, 0x24, 0x1e), 22));
        b.setPadding(dp(18), dp(10), dp(18), dp(10));
        return b;
    }

    private void mostrarInicio() {
        enPagina = false;
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(FONDO);
        LinearLayout raiz = new LinearLayout(this);
        raiz.setOrientation(LinearLayout.VERTICAL);
        raiz.setPadding(dp(24), dp(40), dp(24), dp(24));
        scroll.addView(raiz);

        TextView titulo = new TextView(this);
        titulo.setText("Estante X");
        titulo.setTextColor(ACENTO);
        titulo.setTextSize(30);
        titulo.setTypeface(Typeface.DEFAULT_BOLD);
        raiz.addView(titulo);

        TextView ayuda = new TextView(this);
        ayuda.setText(R.string.elige);
        ayuda.setTextColor(TEXTO2);
        ayuda.setTextSize(15);
        ayuda.setPadding(0, dp(8), 0, dp(20));
        raiz.addView(ayuda);

        lista = new LinearLayout(this);
        lista.setOrientation(LinearLayout.VERTICAL);
        raiz.addView(lista);

        estado = new TextView(this);
        estado.setTextColor(TEXTO2);
        estado.setTextSize(14);
        estado.setPadding(0, dp(12), 0, dp(20));
        raiz.addView(estado);

        direccion = new EditText(this);
        direccion.setHint(R.string.direccion);
        direccion.setHintTextColor(TEXTO2);
        direccion.setTextColor(TEXTO);
        direccion.setSingleLine(true);
        direccion.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        direccion.setImeOptions(EditorInfo.IME_ACTION_GO);
        direccion.setBackground(fondoRedondo(Color.rgb(0x1e, 0x1a, 0x16), 14));
        direccion.setPadding(dp(14), dp(12), dp(14), dp(12));
        direccion.setText(prefs.getString("ultima", ""));
        direccion.setOnEditorActionListener((v, accion, ev) -> {
            conectar(direccion.getText().toString());
            return true;
        });
        raiz.addView(direccion);

        LinearLayout fila = new LinearLayout(this);
        fila.setOrientation(LinearLayout.HORIZONTAL);
        fila.setPadding(0, dp(14), 0, 0);
        Button conectar = boton(R.string.conectar, true);
        conectar.setOnClickListener(v -> conectar(direccion.getText().toString()));
        Button buscar = boton(R.string.buscar, false);
        buscar.setOnClickListener(v -> buscar());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1);
        lp.setMarginEnd(dp(10));
        fila.addView(conectar, lp);
        fila.addView(buscar, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
        raiz.addView(fila);

        setContentView(scroll);
    }

    private void mostrarEquipos(List<Equipo> equipos) {
        lista.removeAllViews();
        for (Equipo e : equipos) {
            TextView t = new TextView(this);
            t.setText(e.nombre + "\n" + e.direccion);
            t.setTextColor(TEXTO);
            t.setTextSize(17);
            t.setGravity(Gravity.CENTER_VERTICAL);
            t.setBackground(fondoRedondo(Color.rgb(0x24, 0x1e, 0x18), 16));
            t.setPadding(dp(16), dp(14), dp(16), dp(14));
            t.setOnClickListener(v -> conectar(e.direccion));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
            lp.bottomMargin = dp(10);
            lista.addView(t, lp);
        }
        estado.setText(equipos.isEmpty() ? getString(R.string.nada)
                : getString(R.string.encontrados, equipos.size()));
        String ultima = prefs.getString("ultima", "");
        for (Equipo e : equipos) {
            if (e.direccion.equals(ultima)) {
                conectar(ultima);
                return;
            }
        }
        if (equipos.size() == 1 && ultima.isEmpty()) {
            conectar(equipos.get(0).direccion);
        }
    }

    // ------------------------------------------------------------------ página del control remoto

    private void crearWeb() {
        web = new WebView(this);
        web.setBackgroundColor(FONDO);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        CookieManager.getInstance().setAcceptCookie(true);
        // la página avisa de logros, bajadas de precio, tiempo de juego... y aquí se muestran como notificaciones
        web.addJavascriptInterface(new Puente(), "EstanteXApp");
        web.setDownloadListener((url, agente, disposicion, tipo, largo) -> descargar(url, agente, disposicion, tipo));
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView v, int codigo, String desc, String url) {
                if (enPagina) {
                    mostrarInicio();
                    estado.setText(getString(R.string.sin_conexion, url));
                }
            }
        });
    }

    private void conectar(String dir) {
        dir = dir.trim().replace("http://", "");
        if (dir.endsWith("/")) {
            dir = dir.substring(0, dir.length() - 1);
        }
        if (dir.isEmpty()) {
            return;
        }
        if (!dir.contains(":")) {
            dir += ":8765";
        }
        prefs.edit().putString("ultima", dir).apply();
        enPagina = true;
        setContentView(web);
        web.loadUrl("http://" + dir + "/");
    }

    @Override
    public boolean onKeyDown(int codigo, KeyEvent ev) {
        // Atrás vuelve a la lista de equipos
        if (codigo == KeyEvent.KEYCODE_BACK && enPagina) {
            mostrarInicio();
            buscar();
            return true;
        }
        return super.onKeyDown(codigo, ev);
    }

    @Override
    protected void onPause() {
        super.onPause();
        CookieManager.getInstance().flush();
    }

    // ------------------------------------------------------------------ notificaciones y descargas

    private void prepararNotificaciones() {
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26 && nm != null) {
            nm.createNotificationChannel(new NotificationChannel(CANAL, getString(R.string.canal),
                    NotificationManager.IMPORTANCE_DEFAULT));
        }
        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        }
    }

    private void notificar(String titulo, String texto) {
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) {
            return;
        }
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CANAL)
                : new Notification.Builder(this);
        b.setSmallIcon(R.mipmap.ic_launcher).setContentTitle(titulo).setContentText(texto).setAutoCancel(true);
        nm.notify(nNotificacion++, b.build());
    }

    /** Lo que la página del control remoto puede pedir a la aplicación. */
    private final class Puente {
        @JavascriptInterface
        public void notificar(String titulo, String texto) {
            principal.post(() -> MainActivity.this.notificar(titulo, texto));
        }
    }

    private void descargar(String url, String agente, String disposicion, String tipo) {
        try {
            String nombre = URLUtil.guessFileName(url, disposicion, tipo);
            DownloadManager.Request r = new DownloadManager.Request(Uri.parse(url));
            r.addRequestHeader("Cookie", CookieManager.getInstance().getCookie(url));
            r.addRequestHeader("User-Agent", agente);
            r.setMimeType(tipo);
            r.setTitle(nombre);
            r.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            r.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, "Estante X/" + nombre);
            DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
            if (dm != null) {
                dm.enqueue(r);
                Toast.makeText(this, getString(R.string.descargando, nombre), Toast.LENGTH_SHORT).show();
            }
        } catch (Exception e) {
            Toast.makeText(this, R.string.sin_descarga, Toast.LENGTH_LONG).show();
        }
    }

    // ------------------------------------------------------------------ descubrimiento

    private InetAddress difusionWifi() {
        try {
            WifiManager wifi = (WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE);
            DhcpInfo dhcp = wifi == null ? null : wifi.getDhcpInfo();
            if (dhcp == null || dhcp.ipAddress == 0) {
                return null;
            }
            int bc = (dhcp.ipAddress & dhcp.netmask) | ~dhcp.netmask;
            byte[] b = new byte[4];
            for (int k = 0; k < 4; k++) {
                b[k] = (byte) ((bc >> (k * 8)) & 0xFF);
            }
            return InetAddress.getByAddress(b);
        } catch (Exception e) {
            return null;
        }
    }

    private void buscar() {
        estado.setText(R.string.buscando);
        lista.removeAllViews();
        new Thread(() -> {
            Map<String, Equipo> encontrados = new LinkedHashMap<>();
            try (DatagramSocket sock = new DatagramSocket()) {
                sock.setBroadcast(true);
                sock.setSoTimeout(300);
                List<InetAddress> destinos = new ArrayList<>();
                destinos.add(InetAddress.getByName("255.255.255.255"));
                InetAddress wifi = difusionWifi();
                if (wifi != null) {
                    destinos.add(wifi);
                }
                for (InetAddress d : destinos) {
                    try {
                        sock.send(new DatagramPacket(PREGUNTA, PREGUNTA.length, d, PUERTO_DESCUBRIR));
                    } catch (Exception ignorado) {
                        // una de las direcciones de difusión puede no estar disponible
                    }
                }
                long fin = System.currentTimeMillis() + 1500;
                byte[] buf = new byte[512];
                while (System.currentTimeMillis() < fin) {
                    DatagramPacket p = new DatagramPacket(buf, buf.length);
                    try {
                        sock.receive(p);
                    } catch (SocketTimeoutException t) {
                        continue;
                    }
                    try {
                        JSONObject j = new JSONObject(new String(p.getData(), 0, p.getLength(), StandardCharsets.UTF_8));
                        // los equipos que solo sincronizan (sin control remoto) no se muestran
                        if (!"estante-x".equals(j.optString("app")) || !j.optBoolean("control", true)) {
                            continue;
                        }
                        String ip = p.getAddress().getHostAddress();
                        String dir = ip + ":" + j.optInt("puerto", 8765);
                        encontrados.put(dir, new Equipo(j.optString("nombre", ip), dir));
                    } catch (Exception ignorado) {
                        // respuesta de otro programa: se descarta
                    }
                }
            } catch (Exception e) {
                // sin red: la lista queda vacía y se puede escribir la dirección a mano
            }
            List<Equipo> res = new ArrayList<>(encontrados.values());
            principal.post(() -> {
                if (!enPagina) {
                    mostrarEquipos(res);
                }
            });
        }).start();
    }
}
