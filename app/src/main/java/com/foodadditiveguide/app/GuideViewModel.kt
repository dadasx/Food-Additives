package com.foodadditiveguide.app

import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.lifecycle.*
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

enum class Phase { Initial, Loading, Content, Empty, Error }
data class Request(val query: String = "", val filters: Filters = Filters(), val page: Int = 0, val serial: Int = 0)
data class GuideState(
    val request: Request, val phase: Phase = Phase.Initial,
    val hits: Results = Results(emptyList(),0), val categories: List<CategoryCount> = emptyList(),
    val metadata: Map<String,String> = emptyMap(), val sources: List<Source> = emptyList(),
    val book: AmendmentBook? = metadata["tw_changes"]?.let(::readAmendments)
)
data class DetailState(val phase: Phase = Phase.Initial, val item: Detail? = null)

@OptIn(ExperimentalCoroutinesApi::class)
class GuideViewModel(private val container: AppContainer, private val saved: SavedStateHandle) : ViewModel() {
    private val modeKey = stringPreferencesKey("mode")
    val mode = container.preferences.data.map { it[modeKey] ?: "system" }
        .stateIn(viewModelScope,SharingStarted.Eagerly,"system")
    fun setMode(value: String) { viewModelScope.launch { container.preferences.edit { it[modeKey] = value } } }

    private val input = MutableStateFlow(Request(saved["query"] ?: "", Filters(saved["category"],saved["tag"])))
    private val mutable = MutableStateFlow(GuideState(input.value))
    val state = mutable.asStateFlow()
    private val selected = MutableStateFlow(DetailState())
    val detail = selected.asStateFlow()
    private var detailJob: Job? = null

    init {
        viewModelScope.launch {
            input.collectLatest { req ->
                try {
                    if (req.page == 0) delay(200)
                    val previous = mutable.value
                    val next = withContext(Dispatchers.IO) {
                        val repo = container.repository
                        val result = repo.search(req.query, req.filters, req.page)
                        val items = if (req.page == 0) result.rows else previous.hits.rows + result.rows
                        val phase = if (items.isEmpty()) Phase.Empty else Phase.Content
                        val info = if (previous.metadata.isEmpty()) GuideState(req,
                            categories = Taxonomy.entries.flatMap { repo.getCategories(it) },
                            metadata = repo.getCatalogMetadata(), sources = repo.getSources()) else previous
                        info.copy(request=req,phase=phase,hits=result.copy(rows=items))
                    }
                    if (input.value==req) mutable.value=next
                } catch (cancel: CancellationException) { throw cancel }
                catch (_: Exception) {
                    if (input.value==req) mutable.update { it.copy(phase=Phase.Error) }
                }
            }
        }
    }

    private fun submit(next: Request) {
        saved["query"]=next.query
        saved["category"]=next.filters.category
        saved["tag"]=next.filters.tag
        mutable.update { it.copy(request=next, phase=Phase.Loading,
            hits=if (next.page==0) Results(emptyList(),0) else it.hits) }
        input.value=next
    }
    fun search(text: String = input.value.query, filters: Filters = input.value.filters) {
        submit(Request(text.take(512),filters,0,input.value.serial+1))
    }
    fun more() {
        val s = state.value
        if (s.phase==Phase.Content && s.hits.rows.size<s.hits.total) submit(s.request.copy(page=s.request.page+1))
    }
    fun loadDetail(id: String) {
        detailJob?.cancel()
        selected.value=DetailState(Phase.Loading)
        detailJob=viewModelScope.launch {
            try {
                val item = withContext(Dispatchers.IO) { container.repository.getDetail(id) }
                selected.value=DetailState(if (item==null) Phase.Empty else Phase.Content,item)
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { selected.value=DetailState(Phase.Error) }
        }
    }
}
