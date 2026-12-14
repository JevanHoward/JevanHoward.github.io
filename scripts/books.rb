# Find a cover for every book in _data/reading.yml and save it to the site.
#
# For each book it tries, in order:
#   1. Open Library's cover for the ISBN, if the book has one
#   2. an Open Library search by title and author
#   3. a Google Books search by title and author
# The first cover found is downloaded to assets/img/books/ and noted in
# _data/book_covers.json, which the Reading page and the home page read.
# Books that already have a cover are left alone, so each run only looks up
# new books. A book removed from the list loses its cover file too.
#
# A GitHub Action (.github/workflows/books.yml) runs this whenever
# _data/reading.yml changes. To run it yourself:  ruby scripts/books.rb
# Add --refresh to look every cover up again.
#
# Ruby's standard library only, so nothing needs installing.
require "yaml"
require "json"
require "date"
require "net/http"
require "uri"
require "fileutils"

LIST = "_data/reading.yml"
OUT = "_data/book_covers.json"
DIR = "assets/img/books"
AGENT = "personal-site-book-covers/1.0 (GitHub Action)"

def get(url, limit = 5)
  uri = URI(url)
  limit.times do
    res = Net::HTTP.start(uri.host, uri.port, use_ssl: uri.scheme == "https",
                          open_timeout: 15, read_timeout: 30) do |http|
      http.request(Net::HTTP::Get.new(uri, "User-Agent" => AGENT))
    end
    case res
    when Net::HTTPRedirection then uri = URI.join(uri.to_s, res["location"])
    when Net::HTTPSuccess then return res
    else return nil
    end
  end
  nil
rescue StandardError => e
  warn "  could not reach #{uri.host}: #{e.message}"
  nil
end

def json(url)
  res = get(url)
  res && JSON.parse(res.body)
rescue JSON::ParserError
  nil
end

# a real picture, not an error page or a 1x1 placeholder
def image(url)
  res = get(url)
  return nil unless res && res["content-type"].to_s.start_with?("image/") && res.body.bytesize > 2000
  res.body
end

def q(s) = URI.encode_www_form_component(s.to_s)

def norm(s) = s.to_s.downcase.gsub(/[^[:alnum:]]+/, " ").strip

def find_cover(book)
  title, author = book["title"].to_s, book["author"].to_s
  isbn = book["isbn"].to_s.gsub(/[^0-9Xx]/, "")
  unless isbn.empty?
    body = image("https://covers.openlibrary.org/b/isbn/#{isbn}-L.jpg?default=false")
    return [body, "Open Library", isbn, nil] if body
  end

  found = json("https://openlibrary.org/search.json?title=#{q(title)}&author=#{q(author)}" \
               "&fields=title,author_name,cover_i,isbn,first_publish_year&limit=10")
  docs = (found && found["docs"]) || []
  # prefer an exact title match that has a cover
  docs = docs.select { |d| d["cover_i"] }
  doc = docs.find { |d| norm(d["title"]) == norm(title) } || docs.first
  if doc
    body = image("https://covers.openlibrary.org/b/id/#{doc['cover_i']}-L.jpg?default=false")
    return [body, "Open Library", (doc["isbn"] || []).first, doc["first_publish_year"]] if body
  end

  found = json("https://www.googleapis.com/books/v1/volumes?q=#{q("intitle:#{title}")}+#{q("inauthor:#{author}")}&maxResults=5")
  ((found && found["items"]) || []).each do |item|
    links = item.dig("volumeInfo", "imageLinks") || {}
    url = links["thumbnail"] || links["smallThumbnail"]
    next unless url
    url = url.sub(/\Ahttp:/, "https:").sub("&edge=curl", "")
    body = image(url.sub(/zoom=\d/, "zoom=2")) || image(url)
    next unless body
    ids = item.dig("volumeInfo", "industryIdentifiers") || []
    isbn13 = ids.find { |i| i["type"] == "ISBN_13" }
    year = item.dig("volumeInfo", "publishedDate").to_s[0, 4]
    return [body, "Google Books", isbn13 && isbn13["identifier"], year.empty? ? nil : year.to_i]
  end
  nil
end

def slug(s) = s.downcase.gsub(/[^a-z0-9]+/, "-").gsub(/\A-|-\z/, "")[0, 80]

refresh = ARGV.include?("--refresh")
books = YAML.safe_load(File.read(LIST), permitted_classes: [Date]) || []
saved = File.exist?(OUT) ? (JSON.parse(File.read(OUT)) rescue {}) : {}
covers = {}

books.each do |book|
  next unless book.is_a?(Hash) && book["title"]
  key = "#{book['title']}|#{book['author']}"
  old = saved[key]
  if old && !refresh && File.exist?(old["cover"].to_s.delete_prefix("/"))
    covers[key] = old
    next
  end
  puts "Looking up: #{book['title']} by #{book['author']}"
  hit = find_cover(book)
  unless hit
    puts "  no cover found; the site shows a plain cloth cover instead"
    next
  end
  body, source, isbn, year = hit
  FileUtils.mkdir_p(DIR)
  path = "#{DIR}/#{slug("#{book['title']} #{book['author']}")}.jpg"
  File.binwrite(path, body)
  covers[key] = { "cover" => "/#{path}", "source" => source, "isbn" => isbn, "year" => year }.compact
  puts "  saved #{path} (#{source})"
end

# remove covers of books no longer on the list
(saved.keys - covers.keys).each do |key|
  file = saved[key]["cover"].to_s.delete_prefix("/")
  File.delete(file) if file.start_with?("#{DIR}/") && File.exist?(file) && covers.none? { |_, c| c["cover"] == "/#{file}" }
end

File.write(OUT, JSON.pretty_generate(covers.sort.to_h) + "\n")
puts "#{covers.size} of #{books.size} book(s) have a cover"
