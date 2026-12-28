package com.foodadditiveguide.app

import com.foodadditiveguide.app.domain.Amendment
import com.foodadditiveguide.app.domain.Timing.*
import java.time.LocalDate
import org.junit.Assert.*
import org.junit.Test

class AmendmentsTest {
    private val revision = LocalDate.parse("2025-05-07")
    private val later = LocalDate.parse("2027-07-01")
    private val row = Amendment("", "", "", "", "", "", later, "after", "before", "early", "common")
    private fun at(day: LocalDate) = row.provisions(day, revision).associate { it.text to it.timing }

    @Test fun beforeSnapshotIsUnknown() {
        assertEquals(mapOf("before" to UNKNOWN, "after" to PENDING, "early" to PENDING, "common" to UNKNOWN),
            at(revision.minusDays(1)))
    }
    @Test fun earlyProvisionStartsInclusively() {
        assertEquals(mapOf("before" to CURRENT, "after" to PENDING, "early" to CURRENT, "common" to CURRENT),
            at(revision))
        assertEquals(at(revision), at(later.minusDays(1)))
    }
    @Test fun previousEndsOnEveOfEffectiveDate() {
        assertEquals(mapOf("before" to HISTORICAL, "after" to CURRENT, "early" to CURRENT, "common" to CURRENT),
            at(later))
        assertEquals(at(later), at(later.plusDays(1)))
        val previous = row.provisions(later, revision).single { it.timing == HISTORICAL }
        assertEquals(LocalDate.parse("2027-06-30"), previous.until)
        assertNull(previous.from)
    }
    @Test fun newCodeDoesNotInheritAFormerRule() {
        val added = row.copy(date=revision, before=null, early=null, common=null)
        assertEquals(CURRENT, added.provisions(revision, revision).single().timing)
    }
}
