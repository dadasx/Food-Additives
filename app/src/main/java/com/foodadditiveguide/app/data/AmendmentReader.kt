package com.foodadditiveguide.app.data

import com.foodadditiveguide.app.domain.Amendment
import com.foodadditiveguide.app.domain.AmendmentBook
import java.time.LocalDate
import org.json.JSONObject

fun readAmendments(json: String): AmendmentBook {
    val obj = JSONObject(json)
    val revision = LocalDate.parse(obj.getString("revision"))
    val notes = obj.getJSONObject("notes")
    val entries = obj.getJSONArray("entries")
    val rows = List(entries.length()) { index ->
        val row = entries.getJSONObject(index)
        fun optional(field: String) = row.optString(field).takeIf { it.isNotBlank() }
        Amendment(
            key = row.getString("key"), stableId = row.getString("stableId"),
            label = row.getString("label"), category = row.getString("category"),
            reason = row.getString("reason"), place = row.getString("place"),
            date = LocalDate.parse(row.getString("date")), after = row.getString("after"),
            before = optional("before"), early = optional("early"), common = optional("common")
        ).also { require(it.date >= revision && notes.has(it.key.take(2))) }
    }
    require(rows.map { it.key }.distinct().size == rows.size)
    return AmendmentBook(revision, obj.getString("order"), obj.getString("summary"),
        notes.keys().asSequence().associateWith { notes.getString(it) }, rows)
}
