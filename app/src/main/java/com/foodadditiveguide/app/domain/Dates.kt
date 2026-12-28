package com.foodadditiveguide.app.domain

import java.time.LocalDate
import java.time.ZoneId

object RegulationEffectiveDateResolver {
    fun resolve(status: String, start: String?, end: String?, date: LocalDate = LocalDate.now(ZoneId.of("Asia/Taipei"))): String {
        if (start == null) return "unknown"
        if (date.isBefore(LocalDate.parse(start))) return "not_yet_effective"
        if (end != null && date.isAfter(LocalDate.parse(end))) return "historical"
        return if (status == "not_yet_effective") "unknown" else status
    }
}
