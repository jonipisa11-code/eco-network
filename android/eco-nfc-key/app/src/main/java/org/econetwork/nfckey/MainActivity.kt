package org.econetwork.nfckey

import android.app.Activity
import android.app.AlertDialog
import android.nfc.Ndef
import android.nfc.NdefMessage
import android.nfc.NdefRecord
import android.nfc.NfcAdapter
import android.nfc.Tag
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.nio.charset.StandardCharsets
import java.util.concurrent.atomic.AtomicBoolean

class MainActivity : Activity(), NfcAdapter.ReaderCallback {
    companion object {
        private const val BITCOIN_ADDRESS = "bc1qt0y8e9q85axvtraqvtrj6en8fsrjqxes48t8rj"
        private const val READER_FLAGS =
            NfcAdapter.FLAG_READER_NFC_A or
            NfcAdapter.FLAG_READER_NFC_B or
            NfcAdapter.FLAG_READER_NFC_F or
            NfcAdapter.FLAG_READER_NFC_V or
            NfcAdapter.FLAG_READER_NO_PLATFORM_SOUNDS
    }

    private var nfcAdapter: NfcAdapter? = null
    private val writeArmed = AtomicBoolean(false)
    @Volatile private var pendingKeyId: String? = null
    private lateinit var status: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        nfcAdapter = NfcAdapter.getDefaultAdapter(this)
        buildScreen()
        showStatus(
            if (nfcAdapter == null) {
                "Este dispositivo no informa de NFC. Comprueba el modelo y los ajustes."
            } else if (nfcAdapter?.isEnabled == true) {
                "NFC disponible. Pulsa Leer tarjeta y acerca una etiqueta."
            } else {
                "Activa NFC en los ajustes del teléfono y vuelve a esta aplicación."
            }
        )
    }

    private fun buildScreen() {
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 28, 24, 24)
            layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        }

        val heading = TextView(this).apply {
            text = "ECO NFC KEY"
            textSize = 26f
            gravity = Gravity.CENTER
        }
        content.addView(heading)

        val subtitle = TextView(this).apply {
            text = "Prototipo v0.1 · lector y escritor NDEF"
            textSize = 14f
            gravity = Gravity.CENTER
            setPadding(0, 8, 0, 24)
        }
        content.addView(subtitle)

        val readButton = Button(this).apply {
            text = "Leer tarjeta NFC"
            setOnClickListener {
                writeArmed.set(false)
                pendingKeyId = null
                showStatus("Modo lectura preparado. Acerca la tarjeta al teléfono.")
            }
        }
        content.addView(readButton)

        val writeButton = Button(this).apply {
            text = "Grabar ECO KEY + Bitcoin"
            setOnClickListener { confirmWrite() }
        }
        content.addView(writeButton)

        val hubNote = TextView(this).apply {
            text = "ECO HUB: no configurado. La lectura NDEF no autentica la tarjeta ni inicia todavía un PING/PONG remoto."
            textSize = 14f
            setPadding(0, 20, 0, 12)
        }
        content.addView(hubNote)

        status = TextView(this).apply {
            textSize = 16f
            setPadding(0, 16, 0, 16)
            text = "Preparado."
        }
        content.addView(status)

        val warning = TextView(this).apply {
            text = "Seguridad: el identificador de esta versión es público y clonable. No contiene claves privadas ni concede permisos. La escritura reemplaza el contenido NDEF existente."
            textSize = 13f
        }
        content.addView(warning)

        val scroll = ScrollView(this).apply { addView(content) }
        setContentView(scroll)
    }

    private fun confirmWrite() {
        val keyId = EcoKeyPayload.newKeyId()
        AlertDialog.Builder(this)
            .setTitle("Confirmar escritura NFC")
            .setMessage(
                "Se reemplazará el mensaje NDEF de la tarjeta por:\n\n" +
                    "• Identificador público ECO: $keyId\n" +
                    "• Bitcoin: bitcoin:$BITCOIN_ADDRESS\n\n" +
                    "No se guardarán claves privadas. Continúa solo si esta es la tarjeta correcta y puedes borrar su contenido actual."
            )
            .setNegativeButton("Cancelar") { _, _ ->
                writeArmed.set(false)
                pendingKeyId = null
                showStatus("Escritura cancelada. No se ha modificado ninguna tarjeta.")
            }
            .setPositiveButton("Confirmar y acercar tarjeta") { _, _ ->
                pendingKeyId = keyId
                writeArmed.set(true)
                showStatus("Modo escritura ARMADO. Acerca ahora la tarjeta que has autorizado sobrescribir.")
            }
            .show()
    }

    override fun onResume() {
        super.onResume()
        val adapter = nfcAdapter ?: return
        if (!adapter.isEnabled) return
        adapter.enableReaderMode(this, this, READER_FLAGS, null)
    }

    override fun onPause() {
        nfcAdapter?.disableReaderMode(this)
        super.onPause()
    }

    override fun onTagDiscovered(tag: Tag) {
        val ndef = Ndef.get(tag)
        if (ndef == null) {
            showStatus("Etiqueta detectada, pero no se reconoce como NDEF. No se ha escrito nada. Tecnologías: ${tag.techList.joinToString()}")
            return
        }

        try {
            ndef.connect()
            if (writeArmed.get()) {
                writeTag(ndef)
            } else {
                readTag(ndef)
            }
        } catch (error: Exception) {
            showStatus("Error NFC: ${error.message ?: error.javaClass.simpleName}. No se ha confirmado ninguna operación.")
        } finally {
            runCatching { ndef.close() }
        }
    }

    private fun readTag(ndef: Ndef) {
        val message = ndef.ndefMessage
        if (message == null) {
            showStatus("Tarjeta NDEF vacía. Pulsa Grabar ECO KEY + Bitcoin para preparar la escritura.")
            return
        }

        var ecoKey: EcoKeyPayload? = null
        var bitcoinUri: String? = null

        message.records.forEach { record ->
            if (record.tnf == NdefRecord.TNF_MIME_MEDIA &&
                record.type.toString(StandardCharsets.UTF_8) == EcoKeyPayload.MIME_TYPE
            ) {
                ecoKey = EcoKeyPayload.parse(record.payload)
            }
            val uri = runCatching { record.toUri()?.toString() }.getOrNull()
            if (uri?.startsWith("bitcoin:", ignoreCase = true) == true) {
                bitcoinUri = uri
            }
        }

        val result = buildString {
            appendLine("Lectura NDEF completada.")
            appendLine("ECO: ${ecoKey?.let { "formato reconocido · ${it.keyId}" } ?: "no encontrado o inválido"}")
            appendLine("Bitcoin: ${bitcoinUri ?: "no encontrado"}")
            appendLine()
            append("Estado de confianza: identificador público; tarjeta NO autenticada. HUB no configurado.")
        }
        showStatus(result)
    }

    private fun writeTag(ndef: Ndef) {
        val keyId = pendingKeyId
        if (keyId == null) {
            writeArmed.set(false)
            showStatus("No hay identificador preparado. No se ha escrito nada.")
            return
        }
        if (!ndef.isWritable) {
            writeArmed.set(false)
            pendingKeyId = null
            showStatus("La tarjeta es de solo lectura. No se ha escrito nada.")
            return
        }

        val message = NdefMessage(
            arrayOf(
                NdefRecord.createMime(
                    EcoKeyPayload.MIME_TYPE,
                    EcoKeyPayload.create(keyId)
                ),
                NdefRecord.createUri(Uri.parse("bitcoin:$BITCOIN_ADDRESS"))
            )
        )

        val requiredBytes = message.toByteArray().size
        if (requiredBytes > ndef.maxSize) {
            writeArmed.set(false)
            pendingKeyId = null
            showStatus("Capacidad insuficiente: hacen falta $requiredBytes bytes y la tarjeta admite ${ndef.maxSize}. No se ha escrito nada.")
            return
        }

        ndef.writeNdefMessage(message)
        writeArmed.set(false)
        pendingKeyId = null
        showStatus(
            "Escritura NDEF comunicada como correcta. Vuelve a pulsar Leer tarjeta y escanéala para verificar ambos registros.\n\n" +
                "Identificador ECO: $keyId\nBitcoin: bitcoin:$BITCOIN_ADDRESS\n\n" +
                "Esto todavía no autentica la tarjeta ni conecta con ECO HUB."
        )
    }

    private fun showStatus(message: String) {
        runOnUiThread { if (::status.isInitialized) status.text = message }
    }
}
