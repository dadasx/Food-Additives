package com.foodadditiveguide.app

import android.net.Uri
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.*
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource as str
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.compose.*
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.*

private data class Tab(val path:String, val label:Int, val icon:ImageVector)
private val tabs = listOf(
    Tab("search", R.string.search, Icons.Default.Search),
    Tab("categories",R.string.categories,Icons.AutoMirrored.Filled.List),
    Tab("settings",R.string.settings,Icons.Default.Settings)
)

@Composable
fun Guide(vm: GuideViewModel, mode: String) {
    val nav = rememberNavController()
    val state by vm.state.collectAsStateWithLifecycle()
    val route = nav.currentBackStackEntryAsState().value?.destination?.route ?: "search"
    val dates = rememberLawDate()
    val tab = tabs.find { it.path == route }
    fun go(path:String) {
        nav.navigate(path) {
            popUpTo("search") { saveState = true }
            launchSingleTop = true
            restoreState = true
        }
    }
    Scaffold(
        modifier=Modifier.imePadding(),
        containerColor=MaterialTheme.colorScheme.background,
        contentWindowInsets=WindowInsets.safeDrawing,
        bottomBar={
            Column(Modifier.background(MaterialTheme.colorScheme.surface).navigationBarsPadding()) {
                Text(str(R.string.notice), Modifier.fillMaxWidth().padding(horizontal=16.dp,vertical=6.dp),
                    color=MaterialTheme.colorScheme.onSurfaceVariant, style=MaterialTheme.typography.bodySmall)
                if (tab!=null) NavigationBar(containerColor=MaterialTheme.colorScheme.surface,windowInsets=WindowInsets(0)) {
                    tabs.forEach { dest ->
                        NavigationBarItem(tab==dest, { go(dest.path) },
                            modifier=Modifier.testTag(dest.path), icon={ Icon(dest.icon,null) }, label={ Text(str(dest.label)) },
                            colors=NavigationBarItemDefaults.colors(indicatorColor=MaterialTheme.colorScheme.primaryContainer,
                                selectedIconColor=MaterialTheme.colorScheme.onPrimaryContainer,
                                selectedTextColor=MaterialTheme.colorScheme.primary))
                    }
                }
            }
        }
    ) { pad ->
        Box(Modifier.fillMaxSize().padding(pad).consumeWindowInsets(pad),contentAlignment=Alignment.TopCenter) {
            Column(Modifier.widthIn(max=760.dp).fillMaxSize()) {
                Row(Modifier.fillMaxWidth().padding(horizontal=16.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically) {
                    if (tab==null) IconButton(onClick={nav.popBackStack()}) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack,str(R.string.back))
                    } else Image(painterResource(R.drawable.guide), null, Modifier.size(38.dp).clip(RoundedCornerShape(11.dp)))
                    Spacer(Modifier.width(10.dp))
                    Text(str(when {
                        route=="search" -> R.string.app_name
                        route=="amendments" -> R.string.amendments
                        tab!=null -> tab.label
                        route.startsWith("detail") -> R.string.detail
                        else -> R.string.sources
                    }),Modifier.weight(1f).semantics { heading() },fontWeight=FontWeight.Bold,fontSize=24.sp,lineHeight=30.sp)
                }
                NavHost(nav,"search") {
                    composable("search") {
                        SearchPage(vm,state,{ nav.navigate("detail/"+Uri.encode(it)) },{ go("categories") }) {
                            nav.navigate("amendments")
                        }
                    }
                    composable("amendments") {
                        val book = state.book
                        if (book != null) AmendmentPage(book, dates) { nav.navigate("detail/"+Uri.encode(it)) }
                        else if (state.phase == Phase.Error) ErrorPanel { vm.search() }
                        else if (state.metadata.isEmpty()) Loading() else NoCatalog()
                    }
                    composable("categories") {
                        Page {
                            if (state.phase==Phase.Error) item { ErrorPanel { vm.search() } }
                            else if (state.categories.isEmpty()) item {
                                if (state.metadata.isEmpty()) Loading() else NoCatalog()
                            }
                            if (state.metadata["preview"]=="upload_names") item { PreviewNote() }
                            items(state.categories,key={it.category.id}) { row ->
                                Surface(onClick={
                                    vm.search("",Filters(category=row.category.id))
                                    go("search")
                                },shape=shape) {
                                    Row(Modifier.fillMaxWidth().padding(16.dp)) {
                                        Text("${row.category.scheme}  ·  ${row.category.nameZh}", Modifier.weight(1f))
                                        Text(row.total.toString(),color=MaterialTheme.colorScheme.primary)
                                    }
                                }
                            }
                            item { Links() }
                        }
                    }
                    composable("settings") { Settings(state,mode,vm::setMode) { nav.navigate("source/$it") } }
                    composable("detail/{id}") { entry ->
                        val id = entry.arguments?.getString("id").orEmpty()
                        LaunchedEffect(id) { vm.loadDetail(id) }
                        val detail by vm.detail.collectAsStateWithLifecycle()
                        DetailPage(detail,state.sources,state.book,dates, { vm.loadDetail(id) }) { nav.navigate("source/$it") }
                    }
                    composable("source/{id}") { entry ->
                        val id=entry.arguments?.getString("id")?.toLongOrNull()
                        val detail by vm.detail.collectAsStateWithLifecycle()
                        SourcePage(state.sources.find { it.id==id },detail.item,state.phase) { vm.search() }
                    }
                }
            }
        }
    }
}

val shape = RoundedCornerShape(16.dp)
@Composable
fun Page(list: LazyListState = rememberLazyListState(), content: LazyListScope.() -> Unit) {
    LazyColumn(Modifier.fillMaxSize(),state=list,contentPadding=PaddingValues(16.dp,8.dp,16.dp,24.dp),
        verticalArrangement=Arrangement.spacedBy(12.dp),content=content)
}

@Composable
fun Panel(title: String, body: @Composable ColumnScope.() -> Unit) {
    Surface(shape=shape,modifier=Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Text(title, Modifier.semantics { heading() },fontSize=20.sp,lineHeight=26.sp,
                fontWeight=FontWeight.SemiBold,color=MaterialTheme.colorScheme.primary)
            body()
        }
    }
}

@Composable
fun Loading() {
    Row(verticalAlignment=Alignment.CenterVertically) {
        CircularProgressIndicator(Modifier.padding(12.dp).size(24.dp))
        Text(str(R.string.loading))
    }
}
@Composable
fun ErrorPanel(retry: ()->Unit) {
    Panel(str(R.string.error)) { Button(onClick=retry) { Text(str(R.string.retry)) } }
}
@Composable
fun NoCatalog() {
    Surface(shape=shape,color=MaterialTheme.colorScheme.primaryContainer) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment=Alignment.CenterVertically) {
                Icon(Icons.Default.Info,null)
                Spacer(Modifier.width(8.dp))
                Text(str(R.string.unavailable),fontWeight=FontWeight.Bold)
            }
            Text(str(R.string.unavailable_body))
        }
    }
}

@Composable
private fun Choice(label:String, active:Boolean, options:List<String>, choose:(Int)->Unit) {
    var expanded by remember { mutableStateOf(false) }
    Box {
        FilterChip(active,{expanded=true},label={Text(label)},modifier=Modifier.heightIn(min=48.dp),
            trailingIcon={ Icon(Icons.Default.ArrowDropDown,null) })
        DropdownMenu(expanded,{expanded=false}) {
            options.forEachIndexed { i,s ->
                DropdownMenuItem(text={Text(s)},onClick={expanded=false; choose(i)})
            }
        }
    }
}

@Composable
private fun SearchPage(vm: GuideViewModel, state: GuideState, show:(String)->Unit, categories:()->Unit, amendments:()->Unit) {
    val keyboard = LocalSoftwareKeyboardController.current
    val focus = LocalFocusManager.current
    LaunchedEffect(Unit) { focus.clearFocus(force = true) }
    val req = state.request
    val f = req.filters
    val preview = state.metadata["preview"] == "upload_names"
    val list = rememberLazyListState()
    var serial by rememberSaveable { mutableIntStateOf(req.serial) }
    LaunchedEffect(req.serial) {
        if (serial != req.serial) { list.scrollToItem(0); serial=req.serial }
    }
    fun submit() { focus.clearFocus(); keyboard?.hide(); vm.search() }
    Page(list) {
        item("input") {
            OutlinedTextField(req.query, { vm.search(it) },Modifier.fillMaxWidth(),
                placeholder={Text(str(if (preview) R.string.query_name else R.string.query))},shape=shape,singleLine=true,
                colors=OutlinedTextFieldDefaults.colors(unfocusedContainerColor=MaterialTheme.colorScheme.surface,
                    focusedContainerColor=MaterialTheme.colorScheme.surface),
                leadingIcon={ IconButton(onClick=::submit) { Icon(Icons.Default.Search,str(R.string.search)) } },
                trailingIcon={ if (req.query.isNotEmpty()) IconButton({vm.search("")}) {
                    Icon(Icons.Default.Clear,str(R.string.clear))
                } },
                keyboardOptions=KeyboardOptions(imeAction=ImeAction.Search),
                keyboardActions=KeyboardActions(onSearch={submit()}))
        }
        item("filters") {
            val tags = Tag.entries
            val labels = listOf(R.string.sodium,R.string.phosphorus,R.string.sensitivity,R.string.other).map { str(it) }
            val active=tags.indexOfFirst { it.name==f.tag }
            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp),
                verticalAlignment=Alignment.CenterVertically) {
                val cats=state.categories.map { it.category }
                if (cats.isEmpty()) OutlinedButton(categories) { Text(str(R.string.categories)) }
                else Choice(cats.find { it.id==f.category }?.nameZh ?: str(R.string.categories),f.category!=null,
                    listOf(str(R.string.all))+cats.map { "${it.scheme} · ${it.nameZh}" }) {
                    vm.search(filters=f.copy(category=cats.getOrNull(it-1)?.id))
                }
                if ((!preview && state.metadata.isNotEmpty()) || active>=0) Choice(labels.getOrNull(active) ?: str(R.string.filter),active>=0,listOf(str(R.string.all))+labels) {
                    vm.search(filters=f.copy(tag=tags.getOrNull(it-1)?.name))
                }
                if (f!=Filters()) TextButton({vm.search("",Filters())}) { Text(str(R.string.reset)) }
                if (state.book != null) TextButton(amendments) { Text(str(R.string.amendments)) }
                OnlineSources()
            }
        }
        if (f.tag!=null) item { Text(str(R.string.tag_hint)) }
        if (preview) item { PreviewNote() }
        else if (state.metadata.isNotEmpty()) item {
            Text(str(R.string.offline,state.metadata["content_version"].orEmpty(),state.metadata["coverage"].orEmpty()),
                style=MaterialTheme.typography.labelLarge,color=MaterialTheme.colorScheme.onSurfaceVariant)
        }
        if (state.phase==Phase.Error) item { ErrorPanel { vm.search() } }
        else if (state.phase==Phase.Empty) {
            when {
                state.hits.problem!=null -> item {
                    Text(str(if (state.hits.problem==Problem.TOO_LONG) R.string.too_long else R.string.invalid))
                }
                state.metadata["coverage"]=="0" -> item { NoCatalog() }
                else -> item { Panel(str(R.string.empty)) { Text(str(if (preview) R.string.preview_tips else R.string.tips)) } }
            }
            if (req.query.isNotBlank()) item { CopyButton(req.query) }
            item { Panel(str(R.string.reading)) { Text(str(R.string.reading_body)) } }
            item { Panel(str(R.string.risk)) { Text(str(R.string.risk_body)) } }
            item { Panel(str(R.string.education)) { Text(str(R.string.adi_body)) } }
            item { Links() }
        }
        if (state.hits.rows.isNotEmpty()) {
            item { Text(str(R.string.count,state.hits.total),fontWeight=FontWeight.SemiBold) }
            items(state.hits.rows,key={it.stableId}) { row ->
                Surface(onClick={keyboard?.hide();show(row.stableId)},shape=shape) {
                    Column(Modifier.fillMaxWidth().padding(16.dp),verticalArrangement=Arrangement.spacedBy(5.dp)) {
                        Text(row.nameZh,style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.Bold)
                        listOfNotNull(row.nameEn,row.categories,row.codes).forEach { Text(it) }
                        Text(str(if (preview) R.string.view_source else R.string.action),color=MaterialTheme.colorScheme.primary,fontWeight=FontWeight.SemiBold)
                    }
                }
            }
            if (state.phase==Phase.Content && state.hits.rows.size<state.hits.total)
                item { OutlinedButton(vm::more,Modifier.fillMaxWidth()) { Text(str(R.string.more)) } }
        }
        if (state.phase==Phase.Loading || state.phase==Phase.Initial) item { Loading() }
    }
}
