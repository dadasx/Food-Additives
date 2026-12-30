package com.foodadditiveguide.app

import android.app.DatePickerDialog
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as str
import androidx.compose.ui.text.font.FontWeight
import com.foodadditiveguide.app.domain.*
import java.time.LocalDate
import java.time.ZoneId
import kotlinx.coroutines.delay

data class LawDate(val day: LocalDate, val custom: Boolean, val set: (LocalDate?) -> Unit)

@Composable
fun rememberLawDate(): LawDate {
    val taipei = remember { ZoneId.of("Asia/Taipei") }
    var selected by rememberSaveable { mutableStateOf<String?>(null) }
    val today by produceState(LocalDate.now(taipei)) {
        while (true) {
            value = LocalDate.now(taipei)
            delay(30_000)
        }
    }
    return LawDate(selected?.let { LocalDate.parse(it) } ?: today, selected != null) {
        selected = it?.toString()
    }
}

@Composable
private fun DateSelector(book: AmendmentBook, dates: LawDate) {
    val context = LocalContext.current
    val day = dates.day
    Text(str(if (dates.custom) R.string.law_as_of else R.string.law_today, day),
        fontWeight = FontWeight.Bold)
    Text(str(R.string.applicable), style = MaterialTheme.typography.bodyMedium)
    Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(GuideTokens.related)) {
        OutlinedButton({
            DatePickerDialog(context, { _, year, month, d ->
                dates.set(LocalDate.of(year, month + 1, d))
            }, day.year, day.monthValue - 1, day.dayOfMonth).apply {
                datePicker.minDate = book.revision.atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()
            }.show()
        }) { Text(str(R.string.pick_day)) }
        if (dates.custom) TextButton({ dates.set(null) }) { Text(str(R.string.use_today)) }
    }
    Text(str(R.string.snapshot, book.revision), style = MaterialTheme.typography.bodySmall)
}

@Composable
fun AmendmentPage(book: AmendmentBook, dates: LawDate, open: (String) -> Unit) {
    var pendingOnly by rememberSaveable { mutableStateOf(false) }
    val pending = book.entries.filter { it.date > dates.day }
    val results = if (pendingOnly) pending else book.entries
    Page {
        item {
            Panel(str(R.string.comparison, book.revision)) {
                Text(book.order, style = MaterialTheme.typography.labelLarge)
                Text(book.summary)
                DateSelector(book, dates)
            }
        }
        item {
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(GuideTokens.related)) {
                FilterChip(!pendingOnly, { pendingOnly = false },
                    label = { Text(str(R.string.all_changes, book.entries.size)) })
                FilterChip(pendingOnly, { pendingOnly = true },
                    label = { Text(str(R.string.pending_changes, pending.size)) })
            }
        }
        if (results.isEmpty()) item { Text(str(R.string.no_pending)) }
        items(results, key = { it.key }) { entry ->
            Surface(onClick = { open(entry.stableId) }, shape = shape) {
                Column(Modifier.fillMaxWidth().padding(GuideTokens.inset), verticalArrangement = Arrangement.spacedBy(GuideTokens.tight)) {
                    Text(entry.key + "  " + entry.label, style = MaterialTheme.typography.titleMedium)
                    Text(entry.category + " · " + entry.reason, style = MaterialTheme.typography.bodyMedium)
                    val status = when {
                        entry.date <= dates.day -> R.string.in_force
                        entry.early != null && dates.day >= book.revision -> R.string.split_date
                        else -> R.string.deferred_change
                    }
                    Text(str(status, entry.date), color = MaterialTheme.colorScheme.primary,
                        fontWeight = FontWeight.SemiBold)
                }
            }
        }
        item { Links() }
    }
}

fun LazyListScope.amendmentDetails(book: AmendmentBook, rows: List<Amendment>, dates: LawDate) {
    item {
        Panel(str(R.string.comparison, book.revision)) {
            DateSelector(book, dates)
        }
    }
    for (row in rows) {
        item {
            Panel(row.key + " · " + row.category) {
                Text(row.reason, fontWeight = FontWeight.Bold)
                Text(row.place, style = MaterialTheme.typography.bodySmall)
                row.provisions(dates.day, book.revision).forEach { ProvisionCard(it) }
                ClassNote(book.notes.getValue(row.key.take(2)))
            }
        }
    }
}

@Composable
fun ClassNote(text: String) {
    var expanded by rememberSaveable { mutableStateOf(false) }
    Column {
        TextButton({ expanded = !expanded }) {
            Text(str(if (expanded) R.string.hide_notes else R.string.show_notes))
        }
        if (expanded) Text(text, style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable
private fun ProvisionCard(part: Provision) {
    val colors = MaterialTheme.colorScheme
    val label = when (part.timing) {
        Timing.CURRENT -> when {
            part.until != null -> str(R.string.prior_until, part.until)
            part.from != null -> str(R.string.current_from, part.from)
            else -> str(R.string.continues)
        }
        Timing.PENDING -> str(R.string.pending_from, part.from.toString())
        Timing.HISTORICAL -> str(R.string.prior_ended, part.until.toString())
        Timing.UNKNOWN -> str(R.string.unknown)
    }
    val background = when (part.timing) {
        Timing.PENDING -> colors.tertiaryContainer
        Timing.CURRENT -> colors.primaryContainer
        else -> colors.surfaceVariant
    }
    Surface(shape = shape, color = background) {
        Column(Modifier.fillMaxWidth().padding(GuideTokens.gap), verticalArrangement = Arrangement.spacedBy(GuideTokens.related)) {
            Text(label, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
            Text(part.text)
        }
    }
}
