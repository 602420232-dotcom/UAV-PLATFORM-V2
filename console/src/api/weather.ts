import { get, post } from './request'

export interface WeatherGrid {
  lon: number
  lat: number
  altitude: number
  windSpeed: number
  windDirection: number
  temperature: number
  humidity: number
  pressure: number
  visibility: number
  weatherCode: number
  source: string
  forecastTime: string
}

export interface WindProfile {
  lon: number
  lat: number
  levels: WindLevel[]
}

export interface WindLevel {
  altitude: number
  windSpeed: number
  windDirection: number
  temperature: number
}

export interface WeatherQueryRequest {
  lon: number
  lat: number
  altitude?: number
  source?: string
  forecastTime?: string
}

export interface WindProfileQueryRequest {
  lon: number
  lat: number
  maxAltitude?: number
  levels?: number
  source?: string
}

/** 后端 WeatherGrid（字段为 longitude/latitude） */
interface RawWeatherGrid {
  longitude: number
  latitude: number
  altitude?: number
  windSpeed?: number
  windDirection?: number
  temperature?: number
  humidity?: number
  pressure?: number
  visibility?: number
  source?: string
  forecastTime?: string
}

function toGrid(raw: RawWeatherGrid): WeatherGrid {
  return {
    lon: raw.longitude,
    lat: raw.latitude,
    altitude: raw.altitude ?? 0,
    windSpeed: raw.windSpeed ?? 0,
    windDirection: raw.windDirection ?? 0,
    temperature: raw.temperature ?? 0,
    humidity: raw.humidity ?? 0,
    pressure: raw.pressure ?? 0,
    visibility: raw.visibility ?? 0,
    weatherCode: 0,
    source: raw.source ?? '',
    forecastTime: raw.forecastTime ?? '',
  }
}

function pointBody(data: WeatherQueryRequest) {
  return {
    longitude: data.lon,
    latitude: data.lat,
    altitude: data.altitude,
    source: data.source,
    forecastTime: data.forecastTime,
  }
}

export const weatherApi = {
  /** 单点气象查询 */
  async queryPoint(data: WeatherQueryRequest): Promise<WeatherGrid> {
    const raw = await post<RawWeatherGrid>('/v1/weather/point', pointBody(data))
    return toGrid(raw)
  },

  /** 区域气象格点查询 */
  async queryRegion(params: {
    minLon: number
    minLat: number
    maxLon: number
    maxLat: number
    altitude?: number
    source?: string
    forecastTime?: string
  }): Promise<WeatherGrid[]> {
    const raw = await get<RawWeatherGrid[]>('/v1/weather/region', params)
    return (raw ?? []).map(toGrid)
  },

  /** 风场剖面查询 */
  async queryWindProfile(data: WindProfileQueryRequest): Promise<WindProfile> {
    const raw = await post<{
      longitude: number
      latitude: number
      levels?: WindLevel[]
    }>('/v1/weather/wind-profile', {
      longitude: data.lon,
      latitude: data.lat,
      maxAltitude: data.maxAltitude,
      levels: data.levels,
      source: data.source,
    })
    return {
      lon: raw.longitude,
      lat: raw.latitude,
      levels: raw.levels ?? [],
    }
  },

  /** 多源融合气象查询 */
  async queryFusion(data: WeatherQueryRequest): Promise<WeatherGrid> {
    const raw = await post<RawWeatherGrid>('/v1/weather/fusion', pointBody(data))
    return toGrid(raw)
  },
}
