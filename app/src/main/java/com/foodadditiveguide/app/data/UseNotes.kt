package com.foodadditiveguide.app.data

import org.json.JSONArray

enum class ExampleKind { tw, ca, us, process, `class` }

data class UseNote(
    val category: Long,
    val label: String,
    val position: Int,
    val effect: String,
    val kind: ExampleKind,
    val example: String,
    val source: Long,
    val cid: Long?
)

fun List<UseNote>.preferred(category: Long?) = firstOrNull { it.category == category } ?: firstOrNull()

internal fun readNotes(json: String?): List<UseNote> {
    if (json == null) return emptyList()
    val entries = JSONArray(json)
    return List(entries.length()) { index ->
        val item = entries.getJSONObject(index)
        UseNote(item.getLong("category"), item.getString("label"), item.getInt("position"),
            item.getString("effect"), ExampleKind.valueOf(item.getString("kind")),
            item.getString("example"), item.getLong("source"), item.optLong("cid").takeIf { it > 0 })
            .also { require(it.effect.isNotBlank() && it.example.isNotBlank() && it.position > 0) }
    }.also { notes ->
        require(notes.isNotEmpty() && notes.distinctBy { it.category }.size == notes.size)
    }
}
