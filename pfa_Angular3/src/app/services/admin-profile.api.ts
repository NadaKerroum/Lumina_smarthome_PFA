import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { ReadDto } from '../dto//-read.dto';
import { UpdateDto } from '../dto//-update.dto';
import { Observable } from 'rxjs';
import { AuthService } from './auth';

@Injectable({ providedIn: 'root' })
export class ProfileApi {
  constructor(private http: HttpClient, private authService: AuthService) {}

  private getHeaders(): HttpHeaders {
    const token = this.authService.getToken();
    if (!token) throw new Error('Token JWT non trouvé');
    return new HttpHeaders({
      'Authorization': `Bearer ${token}`
    });
  }

  getProfile(id: number): Observable<ReadDto> {
    const headers = this.getHeaders();
    return this.http.get<ReadDto>(`http://localhost:8000/api//profile/${id}`, { headers });
  }

  updateProfile(id: number, dto: UpdateDto): Observable<{ message: string; : ReadDto }> {
    const headers = this.getHeaders();
    return this.http.put<{ message: string; : ReadDto }>(`http://localhost:8000/api//profile/${id}`, dto, { headers });
  }
}
