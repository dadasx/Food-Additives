package com.foodadditiveguide.app

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.CatalogRepository
import com.foodadditiveguide.app.data.Seed
import com.foodadditiveguide.app.domain.Filters
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.SQLiteMode
import kotlin.system.measureNanoTime

/** Native SQLite regression sample, never a substitute for release hardware timings. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@SQLiteMode(SQLiteMode.Mode.NATIVE)
class CatalogPerformanceTest {
    @Test fun bundledCatalogQueries() = runBlocking {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val name = "perf-${System.nanoTime()}.db"
        val room = Seed.open(context, name)
        try {
            val repo = CatalogRepository(room.catalog())
            val queries = listOf("玉米糖膠", "黃原膠", "磷酸", "Ｅ２５０", "INS 471", "sodium", "蔗糖酯",
                "沙拉醬", "CAS 7632-00-0", "TW 16-002", "INS 1422", "INS 1442", "Sodium", "果膠",
                "糖精", "Xanthan Gum", "MSG", "甘油", "E954", "E160a(i)")
            for (phase in listOf("first","repeat")) {
                val times = List(100) { index ->
                    val q = queries[index % queries.size]
                    measureNanoTime {
                        val result = repo.search(q, Filters(), 0)
                        if (q=="E160a(i)") assertEquals(0, result.total)
                        else assertTrue(q,result.rows.isNotEmpty())
                        assertTrue(result.rows.size<=40)
                    }
                }.sorted()
                println("Robolectric native SQLite $phase n=100 p50_us=${times[49]/1000} p95_us=${times[94]/1000}")
            }
        } finally {
            room.close()
            context.deleteDatabase(name)
        }
        Unit
    }
}
