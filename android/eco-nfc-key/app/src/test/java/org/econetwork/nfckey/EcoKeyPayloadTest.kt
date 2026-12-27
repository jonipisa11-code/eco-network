package org.econetwork.nfckey

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class EcoKeyPayloadTest {
    @Test
    fun roundTripsGeneratedKeyId() {
        val id = EcoKeyPayload.newKeyId()
        assertEquals(EcoKeyPayload(id), EcoKeyPayload.parse(EcoKeyPayload.create(id)))
    }

    @Test
    fun rejectsWrongProtocol() {
        assertNull(EcoKeyPayload.parse("OTHER|1|00000000-0000-0000-0000-000000000000".toByteArray()))
    }

    @Test
    fun rejectsUnsupportedVersion() {
        assertNull(EcoKeyPayload.parse("ECO-NFC-KEY|2|00000000-0000-0000-0000-000000000000".toByteArray()))
    }

    @Test
    fun rejectsMalformedUuid() {
        assertNull(EcoKeyPayload.parse("ECO-NFC-KEY|1|not-a-uuid".toByteArray()))
    }
}
