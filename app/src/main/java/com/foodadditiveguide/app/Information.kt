package com.foodadditiveguide.app

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import androidx.core.net.toUri
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as str
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.withStyle
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.RegulationEffectiveDateResolver
import com.foodadditiveguide.app.domain.AmendmentBook
import java.time.Instant
import java.time.ZoneId

private const val ISSUE = "https://github.com/dadasx/Food-Additives/issues"
private const val DATA = "https://data.gov.tw/dataset/9640"
private const val LAW = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0040084"
private val domains = setOf("data.gov.tw","api.data.gov.tw","data.fda.gov.tw","www.fda.gov.tw",
    "consumer.fda.gov.tw","law.moj.gov.tw","service.mohw.gov.tw","www.mohw.gov.tw","www.fao.org",
    "codex.fao.org","apps.who.int","www.who.int","food.ec.europa.eu","eur-lex.europa.eu",
    "www.efsa.europa.eu","www.fda.gov","www.ecfr.gov","www.govinfo.gov","www.canada.ca",
    "www.cfs.gov.hk","pubchem.ncbi.nlm.nih.gov","pmc.ncbi.nlm.nih.gov")
fun officialLink(url:String): Boolean = runCatching {
    val uri=java.net.URI(url)
    url==ISSUE || (uri.scheme=="https" && uri.host in domains && uri.userInfo==null && uri.port in setOf(-1,443))
}.getOrDefault(false)

@Composable
fun CopyButton(value:String) {
    val context=LocalContext.current
    TextButton(onClick={
        context.getSystemService(ClipboardManager::class.java)?.setPrimaryClip(ClipData.newPlainText(null,value))
        Toast.makeText(context,R.string.copied,Toast.LENGTH_SHORT).show()
    }) { Text(str(R.string.copy)) }
}
@Composable
private fun External(label:Int,url:String) = ExternalFile(str(label),url)

@Composable
private fun ExternalFile(label:String,url:String) {
    val context=LocalContext.current
    if (officialLink(url)) OutlinedButton(onClick={
        runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, url.toUri()).addCategory(Intent.CATEGORY_BROWSABLE)) }
            .onFailure { Toast.makeText(context,R.string.no_browser,Toast.LENGTH_LONG).show() }
    }) { Text(label) }
}
@Composable
fun PreviewNote() {
    Surface(shape=shape,color=MaterialTheme.colorScheme.primaryContainer) {
        Text(str(R.string.preview_note),Modifier.fillMaxWidth().padding(GuideTokens.gap),
            style=MaterialTheme.typography.bodyMedium)
    }
}

@Composable
fun OnlineSources() {
    var visible by remember { mutableStateOf(false) }
    TextButton({ visible=true }) { Text(str(R.string.online)) }
    if (visible) AlertDialog(onDismissRequest={visible=false},
        title={ Text(str(R.string.official)) },
        text={ Column(Modifier.verticalScroll(rememberScrollState())) {
            Text(str(R.string.external))
            External(R.string.od,DATA)
            External(R.string.law,LAW)
        } },
        confirmButton={TextButton({visible=false}) { Text(str(R.string.back)) }})
}

@Composable
fun Links() {
    Panel(str(R.string.official)) {
        Text(str(R.string.external))
        External(R.string.od,DATA)
        External(R.string.law,LAW)
    }
}

@Composable
fun Settings(state:GuideState,mode:String,choose:(String)->Unit,source:(Long)->Unit) {
    val meta=state.metadata
    Page {
        item {
            Panel(str(R.string.theme)) {
                listOf("system" to R.string.system,"light" to R.string.light,"dark" to R.string.dark).forEach { (key,label) ->
                    FilterChip(mode==key, {choose(key)}, label={Text(str(label))},
                        modifier=Modifier.fillMaxWidth().heightIn(min=GuideTokens.touch))
                }
            }
        }
        item {
            val unknown=str(R.string.unknown)
            Panel(str(R.string.about)) {
                Text(str(R.string.version,BuildConfig.VERSION_NAME,BuildConfig.VERSION_CODE,
                    meta["content_version"] ?: unknown,meta["schema_version"] ?: unknown,
                    meta["source_cutoff"]?.takeUnless { it=="unknown" } ?: unknown,meta["coverage"] ?: unknown))
                if (meta.containsKey("input_rows")) {
                    Text(str(R.string.preview_stats,meta["input_rows"].orEmpty(),meta["matched_rows"].orEmpty(),
                        meta["spec_rows"].orEmpty()))
                    if (meta.containsKey("preview")) PreviewNote() else Text(str(R.string.edition_note))
                    Text(str(R.string.attribution),style=MaterialTheme.typography.bodyMedium)
                    External(R.string.ogdl,"https://data.gov.tw/license")
                }
                Text(str(R.string.license))
            }
        }
        meta["tw_timeline"]?.let { timeline ->
            item {
                var expanded by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
                Panel(str(R.string.law_guide)) {
                    Text(str(R.string.law_scope))
                    Text(str(R.string.law_note))
                    OutlinedButton({expanded = !expanded}) {
                        Text(str(if (expanded) R.string.law_collapse else R.string.law_timeline))
                    }
                    if (expanded) Text(timeline)
                    External(R.string.law,LAW)
                }
            }
        }
        items(state.sources) { s -> OutlinedButton({source(s.id)}) { Text(s.title) } }
        item { Panel(str(R.string.grade)) { Text(str(R.string.grade_body)) } }
        item { Panel(str(R.string.privacy)) { Text(str(R.string.privacy_body)); External(R.string.report,ISSUE) } }
        item { Links() }
    }
}

private fun dateOf(ms:Long) = Instant.ofEpochMilli(ms).atZone(ZoneId.of("Asia/Taipei")).toLocalDate().toString()
private fun Detail.locations():List<Pair<Long,String>> = buildList {
    add(additive.primarySourceId to additive.nameZh)
    refs.filterNot { it.fieldKey=="spec_pdf" }.forEach { add(it.sourceId to it.locator) }
    aliases.forEach { add(it.sourceId to it.alias) }
    codes.forEach { add(it.sourceId to "${it.scheme} ${it.value}") }
    categories.forEach { c -> c.sourceId?.let { add(it to c.nameZh) } }
    uses.forEach { add(it.sourceId to (it.locator ?: it.foodExampleZh)) }
    rules.forEach { add(it.sourceId to it.locator) }
    tags.forEach { add(it.sourceId to it.locator) }
    citations.filter { r -> claims.any { it.id==r.claimId } }.forEach { add(it.sourceId to it.locator) }
    adi.forEach { add(it.sourceId to it.locator) }
}.distinct()

@Composable
fun SourcePage(source:Source?,detail:Detail?,phase:Phase,retry:()->Unit) {
    Page {
        if (source==null) item {
            when(phase) {
                Phase.Error -> ErrorPanel(retry)
                Phase.Loading,Phase.Initial -> Loading()
                else -> Text(str(R.string.unknown))
            }
        } else item {
            val unknown=str(R.string.unknown)
            Panel(source.title) {
                Text("${source.authority} · ${source.jurisdiction} · ${source.language}")
                Text(str(R.string.version_label,source.documentVersion ?: unknown))
                Text(str(R.string.date,source.publishedDate ?: unknown,dateOf(source.retrievedAt)))
                Text(str(R.string.license_label,source.licenseNote ?: unknown))
                Text(source.documentKind)
                detail?.locations()?.filter { it.first==source.id }?.forEach { Text(str(R.string.place,it.second)) }
                source.sha256?.let { Text("SHA-256  $it",style=MaterialTheme.typography.bodySmall) }
                Text(source.url)
                External(R.string.open, source.url)
                CopyButton(source.url)
            }
        }
    }
}

@Composable
private fun Rule(rule:RegulatoryRule) {
    val unknown=str(R.string.unknown)
    val label=when(RegulationEffectiveDateResolver.resolve(rule.status.name,rule.effectiveFrom,rule.effectiveTo)) {
        "permitted_with_conditions" -> R.string.conditions
        "prohibited" -> R.string.prohibited
        "not_listed" -> R.string.not_listed
        "historical" -> R.string.historical
        "not_yet_effective" -> R.string.future
        else -> R.string.unknown
    }
    Text("${rule.jurisdiction} · ${str(label)}",fontWeight=FontWeight.Bold)
    Text(rule.foodCategoryText)
    Text(rule.rawText)
    rule.restrictions?.let { Text(it) }
    Text(str(R.string.dates,rule.effectiveFrom ?: unknown,rule.effectiveTo ?: unknown))
    Text(str(R.string.place,rule.locator))
}

@Composable
fun UseLines(note: UseNote) {
    val kind = when (note.kind) {
        ExampleKind.tw -> R.string.tw_example
        ExampleKind.ca -> R.string.ca_example
        ExampleKind.us -> R.string.us_example
        ExampleKind.`class` -> R.string.class_example
        ExampleKind.process -> R.string.process_example
    }
    val emphasis = SpanStyle(color=MaterialTheme.colorScheme.primary, fontWeight=FontWeight.Bold)
    for ((label, content) in listOf(R.string.effect to note.effect, kind to note.example)) {
        val title = str(label)
        Text(buildAnnotatedString {
            withStyle(emphasis) { append(title) }
            append("　")
            append(content)
        }, style=usageText)
    }
}

@Composable
fun DetailPage(state:DetailState,sources:List<Source>,book: AmendmentBook?,dates: LawDate,retry:()->Unit,category:Long?=null,open:(Long)->Unit) {
    val d=state.item
    val unknown=str(R.string.unknown)
    Page {
        if (d==null) {
            item { when(state.phase) {
                Phase.Error -> ErrorPanel(retry)
                Phase.Empty -> Text(unknown)
                else -> Loading()
            } }
            return@Page
        }
        val preview = d.additive.reviewStatus == Review.needs_review
        item {
            Panel(d.additive.nameZh) {
                Text(d.additive.nameEn ?: unknown)
                if (d.notes.isNotEmpty()) {
                    d.notes.sortedByDescending { it.category == category }.forEach { note ->
                        HorizontalDivider()
                        Text(note.label, style=MaterialTheme.typography.titleMedium,
                            color=MaterialTheme.colorScheme.primary)
                        UseLines(note)
                        Text(str(R.string.use_locator,note.position),style=MaterialTheme.typography.bodySmall,
                            color=MaterialTheme.colorScheme.onSurfaceVariant)
                        if (note.source != 1L) TextButton({open(note.source)}) {
                            Text(str(R.string.use_source, sources.find { it.id == note.source }?.authority ?: unknown))
                        }
                        note.cid?.let { ExternalFile(str(R.string.odor_source),
                            "https://pubchem.ncbi.nlm.nih.gov/compound/$it#section=Odor") }
                    }
                    Text(str(R.string.use_note),style=MaterialTheme.typography.bodyMedium,
                        color=MaterialTheme.colorScheme.onSurfaceVariant)
                } else {
                    Text(d.categories.joinToString(" · ") { "${it.scheme} ${it.nameZh}" }.ifBlank { unknown })
                    if (preview) PreviewNote() else Text(d.additive.summaryZh ?: unknown)
                }
                CopyButton(d.additive.nameZh)
            }
        }
        if (!preview) item {
            Panel(str(R.string.identity)) {
                if (d.aliases.isNotEmpty()) Text(d.aliases.joinToString("、") { it.alias })
                val codes=d.codes.joinToString(" · ") { "${it.scheme} ${it.value}" }
                Text(codes.ifBlank { unknown })
                if (codes.isNotEmpty()) CopyButton(codes)
                Text(str(R.string.code_note),style=MaterialTheme.typography.bodySmall)
            }
        }
        if (preview || d.notes.isNotEmpty()) {
            val changes = book?.entries.orEmpty().filter { it.stableId == d.additive.stableId }
            if (book != null && changes.isNotEmpty()) {
                amendmentDetails(book, changes, dates)
            } else if (book != null && d.refs.any { it.fieldKey == "flavor_note" }) {
                item { ClassNote(book.notes.getValue("10")) }
            }
            item {
                Panel(str(R.string.tw)) {
                    Text(str(R.string.unconfirmed_law))
                    for (rule in d.rules.filter { r -> r.jurisdiction=="TW" && changes.none { it.key==r.sourceRecordKey } }) {
                        var expanded by androidx.compose.runtime.saveable.rememberSaveable(rule.id) { mutableStateOf(false) }
                        Text(rule.foodCategoryText,style=MaterialTheme.typography.titleMedium)
                        Text(str(R.string.law_snapshot),style=MaterialTheme.typography.bodySmall)
                        Text(rule.rawText.replace(Regex("(?<=[一-龥])\\n(?=[一-龥])"),""))
                        rule.restrictions?.let { text ->
                            OutlinedButton({expanded = !expanded}) {
                                Text(str(if (expanded) R.string.hide_notes else R.string.rule_notes))
                            }
                            if (expanded) Text(text)
                        }
                    }
                    d.refs.filter { it.fieldKey=="wording" }.forEach { Text(it.locator) }
                    val matches = d.refs.filter { it.fieldKey=="annex_name" || it.fieldKey=="annex_candidate" }
                    if (matches.isEmpty()) Text(str(R.string.no_annex))
                    else matches.forEach { Text(str(R.string.place,it.locator)) }
                    External(R.string.law,LAW)
                }
            }
            val notes = d.refs.filter { it.fieldKey=="tw_notice" }
            if (changes.isEmpty() && notes.isNotEmpty()) item {
                Panel(str(R.string.law_dates)) {
                    notes.forEach { Text(it.locator) }
                    Text(str(R.string.law_note), style=MaterialTheme.typography.bodySmall)
                }
            }
            val sections = d.refs.filter { it.fieldKey=="spec_section" }
            if (sections.isNotEmpty()) item {
                Panel(str(R.string.spec_annex)) {
                    sections.forEach { Text(it.locator) }
                    Text(str(R.string.spec_scope), style=MaterialTheme.typography.bodySmall)
                }
            }
            val paths = d.refs.filter { it.fieldKey=="spec_pdf" && officialLink(it.locator) }
            if (paths.isNotEmpty()) item {
                Panel(str(R.string.spec_online)) {
                    Text(str(R.string.spec_disclosure))
                    for (ref in paths) {
                        val file = ref.locator.toUri().lastPathSegment ?: continue
                        ExternalFile(file,ref.locator)
                    }
                }
            }
        }
        if (!preview && d.notes.isEmpty()) item { Panel(str(R.string.use)) {
            Text(d.additive.functionExplanationZh ?: unknown)
            if (d.uses.isEmpty()) Text(unknown)
            d.uses.forEach { Text(listOfNotNull(it.foodExampleZh,it.explanationZh).joinToString(" · ")) }
        } }
        if (!preview) for (tw in (if (d.notes.isEmpty()) listOf(true,false) else listOf(false))) item {
            Panel(str(if (tw) R.string.tw else R.string.elsewhere)) {
                val rules=d.rules.filter { (it.jurisdiction=="TW")==tw }
                if (rules.isEmpty()) Text(unknown)
                rules.forEach { Rule(it) }
            }
        }
        item { Panel(str(R.string.health)) {
            if (d.claims.isEmpty()) Text("U · $unknown")
            d.claims.forEach { c ->
                val confidence = when (c.evidenceGrade) {
                    Grade.A -> R.string.grade_a
                    Grade.B -> R.string.grade_b
                    Grade.C -> R.string.grade_c
                    Grade.D -> R.string.grade_d
                    Grade.U -> R.string.grade_u
                }
                Text("${c.evidenceGrade} · ${str(confidence)} · ${c.topic}",fontWeight=FontWeight.Bold)
                Text(str(R.string.opinion_note),style=MaterialTheme.typography.bodyMedium)
                Text(c.claimZh)
                Text(c.reasonZh)
                Text(listOfNotNull(c.studyType,c.population,c.exposure,c.outcome).joinToString(" · "))
                Text(str(R.string.limitations,c.limitations))
                Text(str(R.string.review,c.reviewer,dateOf(c.reviewedAt)))
                d.citations.filter { it.claimId==c.id }.forEach { citation ->
                    val date = sources.find { it.id==citation.sourceId }?.publishedDate ?: unknown
                    Text(str(R.string.place,citation.locator))
                    TextButton({open(citation.sourceId)}) { Text(str(R.string.assessment_source,date)) }
                }
            }
            d.tags.forEach { Text(it.noteZh) }
            if (d.tags.any { it.tag==Tag.contains_sodium }) Text(str(R.string.tag_hint))
            Text(str(R.string.exposure))
        } }
        item { Panel(str(R.string.adi)) {
            if (d.adi.isEmpty()) Text(unknown)
            d.adi.forEach { a ->
                Text("${a.authority} · ${a.assessmentDate ?: unknown}")
                if (a.status!=Adi.not_specified) Text(str(when(a.status) {
                    Adi.not_specified -> R.string.not_specified
                    Adi.not_allocated -> R.string.not_allocated
                    Adi.not_applicable -> R.string.not_applicable
                    Adi.withdrawn -> R.string.withdrawn
                    Adi.numeric -> R.string.numeric
                    Adi.unknown -> R.string.unknown
                }))
                Text(a.interpretationZh)
                Text(str(R.string.group,a.chemicalBasis ?: unknown))
                Text(str(R.string.place,a.locator),style=MaterialTheme.typography.bodyMedium)
                if (a.status==Adi.numeric) Text(str(R.string.original_unit,a.rawText),style=MaterialTheme.typography.bodyMedium)
            }
            Text(str(R.string.adi_body))
        } }
        item { Panel(str(R.string.sources)) {
            val locations=d.locations().groupBy({it.first},{it.second})
            for (s in sources.filter { it.id in locations }) {
                Text("${s.authority} · ${s.documentVersion ?: unknown}")
                Text(str(R.string.date,s.publishedDate ?: unknown,dateOf(s.retrievedAt)))
                Text(locations.getValue(s.id).joinToString(" · "))
                TextButton({open(s.id)}) { Text(s.title) }
            }
        } }
    }
}
