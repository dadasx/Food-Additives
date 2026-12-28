package com.foodadditiveguide.app.domain

import java.time.LocalDate

data class AmendmentBook(
    val revision: LocalDate, val order: String, val summary: String,
    val notes: Map<String, String>, val entries: List<Amendment>
)

enum class Timing { CURRENT, PENDING, HISTORICAL, UNKNOWN }
data class Provision(val timing: Timing, val text: String, val from: LocalDate? = null, val until: LocalDate? = null)

data class Amendment(
    val key: String, val stableId: String, val label: String, val category: String,
    val reason: String, val place: String, val date: LocalDate, val after: String,
    val before: String?, val early: String?, val common: String?
) {
    // The comparison identifies the previous text but does not establish its original start date.
    fun provisions(asOf: LocalDate, revision: LocalDate): List<Provision> = buildList {
        fun amendment(start: LocalDate, text: String) {
            add(Provision(if (asOf < start) Timing.PENDING else Timing.CURRENT, text, from = start))
        }
        before?.let {
            val timing = when {
                asOf < revision -> Timing.UNKNOWN
                asOf < date -> Timing.CURRENT
                else -> Timing.HISTORICAL
            }
            add(Provision(timing, it, until = date.minusDays(1)))
        }
        early?.let { amendment(revision, it) }
        amendment(date, after)
        common?.let { add(Provision(if (asOf < revision) Timing.UNKNOWN else Timing.CURRENT, it)) }
    }.sortedBy { it.timing.ordinal }
}
