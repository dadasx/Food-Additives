package com.foodadditiveguide.app

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.Filters
import com.foodadditiveguide.app.domain.Timing
import java.time.LocalDate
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
        assertEquals("784", meta["matched_rows"])
        assertEquals("407", meta["spec_rows"])
        assertTrue(meta.getValue("tw_timeline").contains("2022-03-10 修正 → 2023-01-01 施行"))
        val book = readAmendments(meta.getValue("tw_changes"))
        assertEquals(50, book.entries.size)
        val cutover = LocalDate.parse("2027-07-01")
        val before = cutover.minusDays(1)
        fun current(code: String, date: LocalDate) = book.entries.single { it.key == code }
            .provisions(date, book.revision).filter { it.timing == Timing.CURRENT }.joinToString { it.text }
        for (row in book.entries) {
            assertTrue(row.provisions(cutover, book.revision).none { it.timing == Timing.PENDING })
            assertTrue(current(row.key, cutover).contains(row.after))
        }
        assertEquals(37,book.entries.count { it.date > before })
        assertTrue("1,200 mg/kg" !in current("07-071", before))
        assertTrue("1,200 mg/kg" in current("07-071", cutover))
        assertTrue("木瓜" in current("07-071", book.revision))
        assertTrue("總含量不得高於600 mg" in current("08-260", before))
        assertTrue("每日鎂之用量不得高於350 mg" in current("08-260", cutover))
        assertTrue("40 mg" in current("08-260", book.revision))
        assertTrue("早產兒" in current("08-109", book.revision))
        assertTrue("羧酸類" in current("10-080", book.revision))
        assertTrue("Trisodium Phosphate" !in current("07-033", before))
        assertTrue("Trisodium Phosphate" in current("13-015", cutover))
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
        assertTrue(detail.refs.any { it.fieldKey=="spec_section" && "§ 16002" in it.locator })
        suspend fun notes(term: String): List<String> {
            val id = search(term).rows.single { it.nameZh==term }.stableId
            val item = repo.getDetail(id)!!
            assertTrue(item.rules.isEmpty())
            return item.refs.filter { it.fieldKey=="tw_notice" }.map { it.locator }
        }
        val wax = notes("棕櫚蠟")
        assertTrue(wax.any { "第 4 款" in it && "木瓜" in it && "2025-05-07" in it })
        assertTrue(wax.any { "2027-07-01" in it })
        assertTrue(notes("檸檬酸鎂").any { "早產兒" in it && "第 2 款" in it })
        assertTrue(notes("亞硒酸鈉").any { "早產兒" in it && "第 5 款" in it })
        assertTrue(notes("乳鐵蛋白").any { "§ 08112" in it && "2023-01-01" in it })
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
