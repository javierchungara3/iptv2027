package com.javier.iptv2027

import android.net.Uri
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.widget.*
import androidx.annotation.OptIn
import androidx.appcompat.app.AppCompatActivity
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.exoplayer.DefaultLoadControl
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.trackselection.DefaultTrackSelector
import androidx.media3.ui.PlayerView
import org.json.JSONArray
import java.net.URL
import kotlin.concurrent.thread

data class Canal(val nombre: String, val grupo: String, val url: String)

@OptIn(UnstableApi::class)
class MainActivity : AppCompatActivity() {

    private var player: ExoPlayer? = null
    private lateinit var playerView: PlayerView
    private lateinit var txtEstado: TextView
    private lateinit var edtBuscar: EditText
    private lateinit var listCanales: ListView
    private lateinit var btnLigero: Button

    private val todosCanales = ArrayList<Canal>()
    private val filtrados = ArrayList<Canal>()
    private var soloLigeros = true

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        playerView = findViewById(R.id.playerView)
        txtEstado = findViewById(R.id.txtEstado)
        edtBuscar = findViewById(R.id.edtBuscar)
        listCanales = findViewById(R.id.listCanales)
        btnLigero = findViewById(R.id.btnLigero)

        iniciarExoPlayer()
        cargarListaDesdeGitHub()

        btnLigero.setOnClickListener {
            soloLigeros = !soloLigeros
            btnLigero.text = if (soloLigeros) "Ligeros (ON)" else "Todos"
            aplicarFiltro()
        }

        edtBuscar.addTextChangedListener(object : TextWatcher {
            override fun afterTextChanged(s: Editable?) = aplicarFiltro()
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
        })

        listCanales.setOnItemClickListener { _, _, position, _ ->
            reproducirCanal(filtrados[position])
        }
    }

    private fun iniciarExoPlayer() {
        val loadControl = DefaultLoadControl.Builder()
            .setBufferDurationsMs(20000, 90000, 8000, 15000)
            .build()

        val trackSelector = DefaultTrackSelector(this).apply {
            setParameters(buildUponParameters().setMaxVideoBitrate(650_000))
        }

        player = ExoPlayer.Builder(this)
            .setLoadControl(loadControl)
            .setTrackSelector(trackSelector)
            .build()

        playerView.player = player

        player?.addListener(object : Player.Listener {
            override fun onPlaybackStateChanged(state: Int) {
                when (state) {
                    Player.STATE_BUFFERING -> txtEstado.text = "⏳ Llenando buffer nativo ExoPlayer..."
                    Player.STATE_READY -> txtEstado.text = "▶ Reproduciendo fluido (ExoPlayer H+)"
                    Player.STATE_ENDED -> txtEstado.text = "⏹ Transmisión finalizada"
                }
            }
            override fun onPlayerError(error: PlaybackException) {
                txtEstado.text = "🔄 Reconectando señal: ${error.errorCodeName}"
                player?.prepare()
                player?.play()
            }
        })
    }

    private fun cargarListaDesdeGitHub() {
        thread {
            try {
                val urlJson = "https://" + "javierchungara3.github.io/iptv2027/canales.json"
                val arr = JSONArray(URL(urlJson).readText())
                for (i in 0 until arr.length()) {
                    val obj = arr.getJSONObject(i)
                    todosCanales.add(Canal(obj.getString("n"), obj.getString("g"), obj.getString("u")))
                }
                runOnUiThread {
                    txtEstado.text = "Listo: ${todosCanales.size} canales (Motor ExoPlayer)"
                    aplicarFiltro()
                }
            } catch (e: Exception) {
                runOnUiThread { txtEstado.text = "Error cargando lista: ${e.message}" }
            }
        }
    }

    private fun aplicarFiltro() {
        val q = edtBuscar.text.toString().lowercase()
        filtrados.clear()
        val nombres = ArrayList<String>()
        for (c in todosCanales) {
            val nl = c.nombre.lowercase()
            if (nl.contains(q) || c.grupo.lowercase().contains(q)) {
                if (soloLigeros && (nl.contains("1080p") || nl.contains("720p") || nl.contains("4k"))) continue
                filtrados.add(c)
                nombres.add("${c.nombre}  [${c.grupo}]")
                if (filtrados.size >= 80) break
            }
        }
        listCanales.adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, nombres)
    }

    private fun reproducirCanal(canal: Canal) {
        txtEstado.text = "📡 Conectando 100% señal a: ${canal.nombre}..."
        player?.stop()
        player?.clearMediaItems()
        player?.setMediaItem(MediaItem.fromUri(Uri.parse(canal.url)))
        player?.prepare()
        player?.playWhenReady = true
    }

    override fun onDestroy() {
        super.onDestroy()
        player?.release()
    }
}
