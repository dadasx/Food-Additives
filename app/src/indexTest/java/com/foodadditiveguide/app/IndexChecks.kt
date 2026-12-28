package com.foodadditiveguide.app

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.Filters
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*

internal fun checkUploadIndex(): Unit = runBlocking {
    val app = ApplicationProvider.getApplicationContext<Context>()
    val name = "index-${System.nanoTime()}.db"
    val room = Seed.open(app, name)
    try {
        val repo = CatalogRepository(room.catalog())
        val meta = repo.getCatalogMetadata()
        assertEquals("upload_names", meta["preview"])
        assertEquals("804", meta["input_rows"])
        assertEquals("53", meta["matched_rows"])
        val cats = repo.getCategories(Taxonomy.TW)
        assertEquals(18,cats.size)
        assertEquals(804,cats.sumOf { it.total })
        suspend fun search(term: String, page: Int=0) = repo.search(term,Filters(),page)
        val first = search("")
        assertEquals(730,first.total)
        assertEquals(40,first.rows.size)
        assertEquals(10,search("",18).rows.size)
        assertTrue(search("磷酸").total>1)
        assertEquals(87,search("sodium").total)
        assertEquals(search("sodium"),search("Sodium"))
        assertEquals(search("玉米糖膠").rows.single().stableId, search("Xanthan Gum").rows.single().stableId)
        val hit = search("蔗糖酯").rows.single()
        assertEquals("脂肪酸蔗糖酯",hit.nameZh)
        val detail = repo.getDetail(hit.stableId)!!
        assertEquals(Review.needs_review,detail.additive.reviewStatus)
        assertTrue(detail.claims.isEmpty() && detail.adi.isEmpty() && detail.rules.isEmpty() && detail.codes.isEmpty())
        assertTrue(detail.refs.any { it.locator.contains("CSV 第 452 筆") })
        assertTrue(detail.refs.any { it.locator.contains("第 131 頁") })
        val pdf = detail.refs.single { it.fieldKey=="spec_pdf" }.locator
        assertTrue(officialLink(pdf) && pdf.endsWith(".pdf"))
        assertEquals(32, repo.search("",Filters(cats.single { it.category.nameZh.contains("乳化劑") }.category.id),0).total)
        for (s in listOf("E250","INS 471","黃原膠","% _","🍏")) assertEquals(0,search(s).total)
        val db=room.openHelper.writableDatabase
        db.execSQL("UPDATE additive SET summary_zh='TEST' WHERE id=1")
        assertThrows(IllegalStateException::class.java) { Seed.validate(db) }
    } finally {
        room.close()
        app.deleteDatabase(name)
    }
}
