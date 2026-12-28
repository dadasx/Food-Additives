package com.foodadditiveguide.app

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.*
import kotlinx.coroutines.runBlocking
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.SQLiteMode
import java.time.LocalDate

class ParserTest {
    @Test fun identifiers() {
        for (s in listOf("E 250","E250","Ｅ２５０")) assertEquals(Identifier("E","250"),IdentifierParser.parse(s))
        assertEquals(Identifier("INS","471"),IdentifierParser.parse("INS 471"))
        assertEquals(Identifier("E","160a(i)"),IdentifierParser.parse("E160a(i)"))
        assertEquals(Identifier("CAS","50-00-0"),IdentifierParser.parse("CAS 50-00-0"))
        assertNull(IdentifierParser.parse("50-00-1"))
        assertEquals(Identifier("TW","01-2"),IdentifierParser.parse("TW 01-2"))
        assertEquals(Identifier(null,"250"),IdentifierParser.parse("250"))
    }
    @Test fun inputBoundsAndTokens() {
        assertEquals(setOf("b200007389"), CjkTokenizer.tokens("𠀀玉",false))
        assertEquals(setOf("u20000"), CjkTokenizer.tokens("𠀀",true))
        assertEquals(Problem.TOO_LONG,SearchPlan.from("玉".repeat(129)).problem)
        assertEquals(Problem.TOO_LONG,SearchPlan.from("a ".repeat(21)).problem)
        assertEquals("\\%\\_\\\\",FtsQueryBuilder.escapeLike("%_\\"))
        assertThrows(IllegalArgumentException::class.java) { FtsQueryBuilder.build(setOf("w OR *")) }
    }
    @Test fun effectiveDates() {
        val day=LocalDate.parse("2026-12-28")
        fun at(s:String?,e:String?=null)=RegulationEffectiveDateResolver.resolve("permitted_with_conditions",s,e,day)
        assertEquals("unknown",at(null))
        assertEquals("historical",at("2020-01-02","2026-12-27"))
        assertEquals("not_yet_effective",at("2026-12-29"))
        assertEquals("permitted_with_conditions",at("2026-12-28"))
    }
}

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@SQLiteMode(SQLiteMode.Mode.NATIVE)
class SearchTest {
    private val room by lazy { Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(),
        CatalogDatabase::class.java).allowMainThreadQueries().build() }
    private val db get() = room.openHelper.writableDatabase
    private val repo by lazy { CatalogRepository(room.catalog()) }
    @Before fun setup() {
        db.execSQL("INSERT INTO source(id,authority,jurisdiction,title,url,retrieved_at,language,document_kind,status) VALUES(1,'TEST','TEST','TEST','',1,'TEST','TEST','TEST')")
    }
    @After fun close() = room.close()
    // Isolated string probes only. No health, legal or substance assertions.
    private fun index(key: Int, name: String, alias: String="", body: String="") {
        val terms = FtsQueryBuilder.terms("$name\n$alias\n$body",true).joinToString(" ")
        db.execSQL("INSERT INTO additive(id,stable_id,name_zh,normalized_name,kind,review_status,is_active,primary_source_id) VALUES(?,?,?,?,'unknown','reviewed',1,1)",arrayOf<Any>(key,"test$key",name,name))
        db.execSQL("INSERT INTO search_document VALUES(?,?,?,'',?,?)",arrayOf<Any>(key,name,alias,body,terms))
        db.execSQL("INSERT INTO additive_fts(rowid,index_terms) VALUES(?,?)",arrayOf<Any>(key,terms))
    }
    private suspend fun ids(q: String, p:Int=0, f:Filters=Filters())=repo.search(q,f,p).rows.map { it.stableId }
    @Test fun continuousMixedRankAndAliasDedupe() = runBlocking {
        index(1,"甲蔗糖酯乙","abc\nabc","sodium")
        index(2,"蔗糖丙糖酯","abc")
        index(3,"蔗糖酯","乙")
        index(4,"甲","蔗糖酯")
        index(5,"乙","","蔗糖酯")
        assertEquals(listOf("test3","test4","test1","test5"),ids("蔗糖酯"))
        assertEquals(5,ids("酯").size)
        assertEquals(2,ids("abc").size)
        for (q in listOf("Sodium","sodium","蔗糖 sodium","ODIU","ＳＯＤ")) assertEquals(listOf("test1"),ids(q))
    }
    @Test fun literalProbesAndOperators() = runBlocking {
        index(1,"玉米糖膠")
        index(2,"黃原膠")
        index(3,"磷酸")
        index(4,"磷酸鹽")
        assertEquals(2,ids("磷酸").size)
        assertEquals(1,ids("玉米糖膠").size)
        assertEquals(1,ids("黃原膠").size)
        assertEquals(4,ids("   ").size)
        for (q in listOf("\" OR *","% _","'","%' OR 1=1 --","🍏","(NEAR *","不存在","甲".repeat(129)))
            assertTrue(q,ids(q).isEmpty())
    }
    @Test fun exactCodesWithoutMappingToSubstances() = runBlocking {
        listOf("E" to "250","INS" to "471","E" to "160a(i)","E" to "160a(ii)","TW" to "250","CAS" to "50-00-0").forEachIndexed { i, pair ->
            index(i+1,"test")
            db.execSQL("INSERT INTO additive_identifier(additive_id,scheme,value,normalized_value,source_id) VALUES(?,?,?,?,1)",
                arrayOf<Any>(i+1,pair.first,pair.second,pair.second))
        }
        for (s in listOf("250","E250","Ｅ２５０","E 250")) assertEquals(listOf("test1"),ids(s))
        assertEquals(listOf("test2"),ids("INS 471"))
        assertEquals(listOf("test3"),ids("E160a(i)"))
        assertEquals(listOf("test5"),ids("TW250"))
        assertEquals(listOf("test6"),ids("50-00-0"))
    }
    @Test fun pagingAndFilters() = runBlocking {
        for (i in 1..43) index(i,"test")
        db.execSQL("INSERT INTO category VALUES(1,'TW','TEST','TEST',NULL,1)")
        db.execSQL("INSERT INTO additive_category VALUES(41,1,1)")
        db.execSQL("INSERT INTO attention_tag VALUES(1,41,'other','TEST',1,'TEST','reviewed')")
        assertEquals(listOf("test41"),ids("test",0,Filters(1,"other")))
        assertTrue(ids("test",0,Filters(1,"sensitivity")).isEmpty())
        assertEquals(43,repo.search("test",Filters(),0).total)
        assertEquals(40,ids("").size)
        assertEquals(listOf("test41","test42","test43"),ids("",1))
    }
}
