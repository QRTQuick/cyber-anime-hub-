// Part 1 of Cyber Anime Hub
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:cached_network_image/cached_network_image.dart';

void main() {
  runApp(CyberAnimeHub());
}

class CyberAnimeHub extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '⚡ Cyber Anime Hub ⚡',
      theme: ThemeData(
        brightness: Brightness.dark,
        primaryColor: Colors.cyanAccent,
        scaffoldBackgroundColor: Color(0xFF0a0f1c),
        textTheme: TextTheme(
          bodyMedium: TextStyle(color: Colors.white),
        ),
      ),
      home: HomePage(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class HomePage extends StatefulWidget {
  @override
  _HomePageState createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  List _animeList = [];
  String _selectedCategory = 'latest';
  TextEditingController _searchController = TextEditingController();

  @override
  void initState() {
    super.initState();
    fetchLatestAnime();
  }

  Future<void> fetchLatestAnime() async {
    setState(() => _selectedCategory = 'latest');
    try {
      final response =
          await http.get(Uri.parse('https://api.jikan.moe/v4/seasons/now'));
      final data = json.decode(response.body);
      setState(() => _animeList = data['data']);
    } catch (e) {
      print('Error fetching latest anime: $e');
    }
  }

  Future<void> fetchUpcomingAnime() async {
    setState(() => _selectedCategory = 'upcoming');
    try {
      final response =
          await http.get(Uri.parse('https://api.jikan.moe/v4/seasons/upcoming'));
      final data = json.decode(response.body);
      setState(() => _animeList = data['data']);
    } catch (e) {
      print('Error fetching upcoming anime: $e');
    }
  }

  Future<void> fetchPopularAnime() async {
    setState(() => _selectedCategory = 'popular');
    try {
      final response = await http.get(Uri.parse(
          'https://api.jikan.moe/v4/anime?order_by=popularity&sort=desc&limit=12'));
      final data = json.decode(response.body);
      setState(() => _animeList = data['data']);
    } catch (e) {
      print('Error fetching popular anime: $e');
    }
  }

  Future<void> searchAnime(String query) async {
    if (query.isEmpty) return;
    try {
      final response = await http
          .get(Uri.parse('https://api.jikan.moe/v4/anime?q=$query&limit=12'));
      final data = json.decode(response.body);
      setState(() => _animeList = data['data']);
    } catch (e) {
      print('Error searching anime: $e');
    }
  }

  Widget animeCard(anime) {
    return GestureDetector(
      onTap: () {
        Navigator.push(
            context,
            MaterialPageRoute(
                builder: (_) => AnimeDetailPage(anime: anime)));
      },
      child: Container(
        decoration: BoxDecoration(
          color: Color(0xFF101524),
          borderRadius: BorderRadius.circular(10),
          border: Border.all(color: Colors.cyanAccent),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Expanded(
              flex: 6,
              child: CachedNetworkImage(
                imageUrl: anime['images']['jpg']['image_url'],
                placeholder: (context, url) =>
                    Center(child: CircularProgressIndicator()),
                errorWidget: (context, url, error) => Icon(Icons.error),
                fit: BoxFit.cover,
              ),
            ),
            Expanded(
              flex: 4,
              child: Padding(
                padding: const EdgeInsets.all(6.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    Text(
                      anime['title'] ?? 'N/A',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                          color: Colors.greenAccent,
                          fontWeight: FontWeight.bold),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                    Text(
                      'Episodes: ${anime['episodes'] ?? 'N/A'} | Score: ${anime['score'] ?? 'N/A'}',
                      textAlign: TextAlign.center,
                      style: TextStyle(color: Colors.pinkAccent, fontSize: 12),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                    ),
                    Text(
                      'Status: ${anime['status'] ?? 'N/A'}',
                      style:
                          TextStyle(color: Colors.purpleAccent, fontSize: 12),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('⚡ Cyber Anime Hub ⚡'),
        backgroundColor: Color(0xFF0a0f1c),
        actions: [
          IconButton(
            icon: Icon(Icons.info_outline),
            onPressed: () {
              showAboutDialog(
                context: context,
                applicationName: 'Cyber Anime Hub',
                applicationVersion: '1.0.0',
                children: [
                  Text(
                      'Browse Latest, Upcoming, Popular anime and view details.\nAll content is fetched from Jikan API for informational use only.\n\nDeveloped by Q.R.T'),
                ],
              );
            },
          )
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: EdgeInsets.all(8.0),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _searchController,
                    decoration: InputDecoration(
                      hintText: 'Search Anime (e.g., Naruto)',
                      filled: true,
                      fillColor: Color(0xFF101524),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(8),
                        borderSide: BorderSide(color: Colors.pinkAccent),
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(8),
                        borderSide: BorderSide(color: Colors.cyanAccent),
                      ),
                    ),
                  ),
                ),
                SizedBox(width: 8),
                ElevatedButton(
                  onPressed: () => searchAnime(_searchController.text),
                  style:
                      ElevatedButton.styleFrom(backgroundColor: Colors.pinkAccent),
                  child: Text('Search'),
                ),
              ],
            ),
          ),

          // Category buttons
          Padding(
            padding: EdgeInsets.symmetric(vertical: 8.0, horizontal: 4),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                ElevatedButton(
                  onPressed: fetchLatestAnime,
                  style: ElevatedButton.styleFrom(
                      backgroundColor: _selectedCategory == 'latest'
                          ? Colors.cyanAccent
                          : Colors.pinkAccent),
                  child: Text('Latest'),
                ),
                ElevatedButton(
                  onPressed: fetchUpcomingAnime,
                  style: ElevatedButton.styleFrom(
                      backgroundColor: _selectedCategory == 'upcoming'
                          ? Colors.cyanAccent
                          : Colors.pinkAccent),
                  child: Text('Upcoming'),
                ),
                ElevatedButton(
                  onPressed: fetchPopularAnime,
                  style: ElevatedButton.styleFrom(
                      backgroundColor: _selectedCategory == 'popular'
                          ? Colors.cyanAccent
                          : Colors.pinkAccent),
                  child: Text('Popular'),
                ),
              ],
            ),
          ),

          Expanded(
            child: GridView.builder(
              padding: EdgeInsets.all(8),
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: MediaQuery.of(context).size.width > 1200
                    ? 4
                    : MediaQuery.of(context).size.width > 800
                        ? 3
                        : 2,
                childAspectRatio: 0.6,
                crossAxisSpacing: 8,
                mainAxisSpacing: 8,
              ),
              itemCount: _animeList.length,
              itemBuilder: (context, index) {
                return animeCard(_animeList[index]);
              },
            ),
          ),

          // Footer with branding
          Padding(
            padding: const EdgeInsets.all(8.0),
            child: Text(
              'Developed by Q.R.T | Powered by Jikan API',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.grey, fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }
}
// Part 2 of Cyber Anime Hub
class AnimeDetailPage extends StatelessWidget {
  final Map anime;

  AnimeDetailPage({required this.anime});

  @override
  Widget build(BuildContext context) {
    String title = anime['title'] ?? 'N/A';
    String synopsis = anime['synopsis'] ?? 'No synopsis available.';
    String episodes = anime['episodes']?.toString() ?? 'N/A';
    String score = anime['score']?.toString() ?? 'N/A';
    String status = anime['status'] ?? 'N/A';
    String release = anime['aired']?['string'] ?? 'N/A';
    String genres = (anime['genres'] as List)
        .map((g) => g['name'])
        .join(', ')
        .toString();

    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        backgroundColor: Color(0xFF0a0f1c),
      ),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            // Poster with responsive box
            Container(
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.cyanAccent, width: 2),
              ),
              clipBehavior: Clip.hardEdge,
              child: CachedNetworkImage(
                imageUrl: anime['images']['jpg']['image_url'],
                placeholder: (context, url) =>
                    Container(height: 300, child: Center(child: CircularProgressIndicator())),
                errorWidget: (context, url, error) => Icon(Icons.error, size: 50),
                height: 300,
                width: double.infinity,
                fit: BoxFit.cover,
              ),
            ),
            SizedBox(height: 12),

            // Title
            Text(
              title,
              style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: Colors.greenAccent),
              textAlign: TextAlign.center,
            ),
            SizedBox(height: 8),

            // Info row
            Text(
              'Episodes: $episodes | Score: $score | Status: $status | Release: $release',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.pinkAccent, fontSize: 14),
            ),
            SizedBox(height: 8),

            // Genres
            Text(
              'Genres: ${genres.isEmpty ? 'N/A' : genres}',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.purpleAccent, fontSize: 14),
            ),
            SizedBox(height: 12),

            // Synopsis
            Container(
              padding: EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: Color(0xFF101524),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: Colors.cyanAccent),
              ),
              child: Text(
                synopsis,
                style: TextStyle(color: Colors.cyanAccent, fontSize: 16),
                textAlign: TextAlign.justify,
              ),
            ),

            SizedBox(height: 12),
            // Footer
            Text(
              'Developed by Q.R.T | Powered by Jikan API',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.grey, fontSize: 12),
            ),
          ],
        ),
      ),
    );
  }
}