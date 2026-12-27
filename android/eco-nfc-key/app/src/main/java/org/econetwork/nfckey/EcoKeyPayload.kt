package org.econetwork.nfckey

import java.nio.charset.StandardCharsets
import java.util.UUID

data class EcoKeyPayload(val keyId: String) {
    companion object {
        const val MIME_TYPE = "application/vnd.eco.nfc-key"
        private const val PREFIX = "ECO-NFC-KEY"
        private const val VERSION = "1"

        fun create(keyId: String): ByteArray {
            require(isValidKeyId(keyId)) { "Invalid ECO key ID" }
            return "$PREFIX|$VERSION|$keyId".toByteArray(StandardCharsets.UTF_8)
        }

        fun parse(bytes: ByteArray): EcoKeyPayload? {
            val value = bytes.toString(StandardCharsets.UTF_8)
            val fields = value.split("|")
            if (fields.size != 3 || fields[0] != PREFIX || fields[1] != VERSION) {
                return null
            }
            val keyId = fields[2]
            return if (isValidKeyId(keyId)) EcoKeyPayload(keyId) else null
        }

        fun newKeyId(): String = UUID.randomUUID().toString()

        private fun isValidKeyId(value: String): Boolean =
            runCatching { UUID.fromString(value).toString() == value.lowercase() }
                .getOrDefault(false)
    }
}
